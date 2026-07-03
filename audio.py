import sounddevice as sd
import numpy as np
import threading
import time
from typing import Optional


class AudioBeat:
    def __init__(self) -> None:
        self.running: bool = False
        self.level: int = 0
        self.sensitivity: float = 1.0  # User manual sensitivity (default 1.0)
        self.auto_sensitivity: bool = True  # Toggle for auto vs manual sensitivity
        self.device: Optional[int] = None
        self.stream: Optional[sd.InputStream] = None

        # Audio history & tracking
        self._history: list[float] = []
        self._max_diff: float = 0.0
        self._level_float: float = 0.0

        devices = sd.query_devices()
        hostapis = sd.query_hostapis()

        # Prioritas: WASAPI
        for i, d in enumerate(devices):
            api = hostapis[d["hostapi"]]["name"]
            if (
                "Stereo Mix" in d["name"]
                and "Windows WASAPI" in api
                and d["max_input_channels"] > 0
            ):
                self.device = i
                break

        # Kalau WASAPI tidak ada, baru pakai DirectSound / MME
        if self.device is None:
            for i, d in enumerate(devices):
                if (
                    "Stereo Mix" in d["name"]
                    and d["max_input_channels"] > 0
                ):
                    self.device = i
                    break

        # Fallback ke default input device jika Stereo Mix tidak ditemukan sama sekali
        if self.device is None:
            self.device = sd.default.device[0]

        print("AudioBeat selected device index:", self.device)

    def get_level(self) -> int:
        return self.level

    def start(self) -> None:
        if self.running:
            return

        if self.device is None:
            raise Exception("No input device found.")

        try:
            info = sd.query_devices(self.device)
            samplerate = int(info["default_samplerate"])
        except Exception:
            samplerate = 44100

        blocksize = 1024
        self._history = []
        self._max_diff = 0.0
        self._level_float = 0.0
        self.level = 0

        def callback(indata: np.ndarray, frames: int, time_info: dict, status: sd.CallbackFlags) -> None:
            if status:
                return
            if not self.running:
                return

            # 1. Convert to mono
            mono = np.mean(indata, axis=1)

            # 2. Hanning Window to reduce spectral leakage
            window = np.hanning(len(mono))
            windowed = mono * window

            # 3. FFT
            fft_data = np.abs(np.fft.rfft(windowed))
            freqs = np.fft.rfftfreq(len(mono), 1 / samplerate)

            # 4. Band-pass 20Hz–150Hz (Focus on core Kick/Bass frequencies)
            bass_indices = (freqs >= 20) & (freqs <= 150)
            if np.any(bass_indices):
                energy = float(np.mean(fft_data[bass_indices]))
            else:
                energy = 0.0

            # 5. History Buffer (keep ~43 blocks, which is approx 1 sec at 44100Hz/1024)
            self._history.append(energy)
            if len(self._history) > 43:
                self._history.pop(0)

            avg_energy = sum(self._history) / len(self._history) if self._history else 1e-5

            # Calculate variance to scale the detection threshold dynamically
            variance = sum((x - avg_energy) ** 2 for x in self._history) / len(self._history) if self._history else 0.0
            
            # Dynamic threshold multiplier C based on signal variance
            # High variance (dynamic beat) -> higher C (needs stronger peak to trigger)
            # Low variance (constant hum/flat bass) -> lower C (trigger on smaller changes)
            C = 1.02 + min(0.35, max(0.03, variance * 10000.0))
            threshold = avg_energy * C

            # Peak Detection
            if energy > threshold:
                diff = energy - threshold
            else:
                diff = 0.0

            # 6. Auto vs Manual Sensitivity
            if self.auto_sensitivity:
                # Slowly decay max difference over time to adapt to volume changes
                self._max_diff = max(diff, self._max_diff * 0.992 + 1e-6)
                if self._max_diff > 1e-5:
                    beat_level = (diff / self._max_diff) * 100.0
                else:
                    beat_level = 0.0
            else:
                # Manual Sensitivity slider scaling
                beat_level = diff * 3500.0 * self.sensitivity
                beat_level = min(100.0, max(0.0, beat_level))

            # 7. Envelope Follower (Fast Attack, Fast/Adaptive Decay)
            # Fast attack (instant) to hit the beat immediately,
            # faster decay (0.75) to separate fast consecutive kick beats.
            if beat_level > self._level_float:
                self._level_float = beat_level
            else:
                # Quick decay to return to zero before the next fast beat
                self._level_float = self._level_float * 0.75 + beat_level * 0.25

            self.level = int(self._level_float)

        self.stream = sd.InputStream(
            samplerate=samplerate,
            channels=2,
            device=self.device,
            blocksize=blocksize,
            callback=callback,
        )
        self.stream.start()
        self.running = True

    def stop(self) -> None:
        if not self.running:
            return

        self.running = False
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None