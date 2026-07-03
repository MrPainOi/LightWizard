import threading
import time
from typing import Optional, Callable
from wiz import WizLight
from audio import AudioBeat


class Controller:
    def __init__(self, log_callback: Optional[Callable[[str], None]] = None) -> None:
        self.wiz: Optional[WizLight] = None
        self.audio: AudioBeat = AudioBeat()
        self.music_active: bool = False
        self.music_thread: Optional[threading.Thread] = None
        self.log_callback: Optional[Callable[[str], None]] = log_callback
        self.last_sent_time: float = 0.0
        self.color_template: str = "gradient"

    def log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[Controller] {message}")

    def connect_light(self, ip: str) -> bool:
        self.log(f"Connecting to light at IP: {ip}...")
        try:
            light = WizLight(ip)
            if light.connect():
                self.wiz = light
                self.log("Connected to light successfully.")
                return True
            else:
                self.log("Connection failed: No response from light.")
                return False
        except Exception as e:
            self.log(f"Connection error: {e}")
            return False

    def turn_on(self) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        self.log("Turning light ON.")
        self.wiz.set_state(True)

    def turn_off(self) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        self.log("Turning light OFF.")
        self.wiz.set_state(False)

    def set_brightness(self, value: int) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        self.log(f"Setting brightness to: {value}%")
        self.wiz.set_brightness(value)

    def set_color(self, r: int, g: int, b: int) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        self.log(f"Setting RGB color to: ({r}, {g}, {b})")
        self.wiz.set_color(r, g, b)

    def set_white(self, temp: int, brightness: int) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        self.log(f"Setting white light to: {temp}K, Brightness: {brightness}%")
        self.wiz.set_white(temp, brightness)

    def set_sensitivity(self, value: float) -> None:
        self.audio.sensitivity = value

    def set_auto_sensitivity(self, value: bool) -> None:
        self.audio.auto_sensitivity = value
        self.log(f"Auto Sensitivity set to: {value}")

    def set_color_template(self, template: str) -> None:
        self.color_template = template
        self.log(f"Music color template set to: {template}")

    def start_music(self) -> None:
        if not self.wiz:
            self.log("Action failed: Light not connected.")
            return
        if self.music_active:
            return

        self.log("Starting Music Mode...")
        try:
            self.audio.start()
            self.music_active = True
            self.music_thread = threading.Thread(target=self._music_loop, daemon=True)
            self.music_thread.start()
            self.log("Music Mode active.")
        except Exception as e:
            self.log(f"Failed to start Music Mode: {e}")

    def stop_music(self) -> None:
        if not self.music_active:
            return

        self.log("Stopping Music Mode...")
        self.music_active = False
        if self.music_thread:
            self.music_thread.join(timeout=1.0)
            self.music_thread = None
        self.audio.stop()
        self.log("Music Mode stopped.")

    def _music_loop(self) -> None:
        last_level = -1
        while self.music_active:
            current_level = self.audio.get_level()
            now = time.time()
            level_diff = abs(current_level - last_level)

            # Optimisasi: Rate limiter / change filter (20 FPS update loop)
            # Only send UDP package if level has changed significantly,
            # or if it's a boundary value (0 or 100), or if 0.5 seconds elapsed (heartbeat sync).
            if (
                level_diff >= 3 
                or (current_level in (0, 100) and level_diff > 0)
                or (now - self.last_sent_time > 0.5)
            ):
                if self.wiz:
                    self.wiz.music(current_level, self.color_template)
                last_level = current_level
                self.last_sent_time = now

            time.sleep(0.05)  # 20 FPS (50ms interval)
