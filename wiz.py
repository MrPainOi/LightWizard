import socket
import json
from typing import Optional, Tuple, Dict, Any


class WizLight:
    def __init__(self, ip: str, port: int = 38899) -> None:
        self.ip: str = ip
        self.port: int = port

    def _send(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(0.5)  # Set 0.5s timeout for local networks

        try:
            sock.sendto(
                json.dumps(data).encode(),
                (self.ip, self.port)
            )
            result, _ = sock.recvfrom(4096)
            return json.loads(result.decode())
        except socket.timeout:
            return None
        except Exception:
            return None
        finally:
            sock.close()

    def connect(self) -> bool:
        """Test connection to the bulb by fetching its state."""
        state = self.get_state()
        return state is not None

    def get_state(self) -> Optional[Dict[str, Any]]:
        """Fetch current bulb state."""
        return self._send({
            "method": "getPilot",
            "params": {}
        })

    def set_state(self, state: bool) -> None:
        """Turn the light ON or OFF."""
        self._send({
            "method": "setPilot",
            "params": {
                "state": state
            }
        })

    def set_brightness(self, value: int) -> None:
        """Set the dimming percentage (10 to 100)."""
        value = max(10, min(100, int(value)))
        self._send({
            "method": "setPilot",
            "params": {
                "state": True,
                "dimming": value
            }
        })

    def set_color(self, r: int, g: int, b: int) -> None:
        """Set the light RGB color."""
        self._send({
            "method": "setPilot",
            "params": {
                "state": True,
                "r": max(0, min(255, int(r))),
                "g": max(0, min(255, int(g))),
                "b": max(0, min(255, int(b)))
            }
        })

    def set_white(self, temp: int = 4200, brightness: int = 100) -> None:
        """Set the white temperature (2700K - 6500K) and brightness."""
        temp = max(2700, min(6500, int(temp)))
        brightness = max(10, min(100, int(brightness)))
        self._send({
            "method": "setPilot",
            "params": {
                "state": True,
                "temp": temp,
                "dimming": brightness
            }
        })

    def music(self, level: int, template: str = "gradient") -> None:
        """
        Map the beat level (0-100) to color and brightness based on a template.
        Templates:
        - "gradient": Blue -> Green -> Yellow -> Red
        - "rainbow": Full cycle RGB rainbow
        - "monochrome": Pure white (4200K) with dynamic brightness
        - "sunset": Warm Fire Sunset (Orange -> Yellow -> Red)
        """
        # Map level to brightness (10 to 100)
        dimming = max(10, min(100, 10 + int(level * 0.9)))

        if template == "monochrome":
            self._send({
                "method": "setPilot",
                "params": {
                    "state": True,
                    "temp": 4200,
                    "dimming": dimming
                }
            })
            return

        if template == "rainbow":
            # Map level (0-100) across full hue cycle (Red -> Yellow -> Green -> Cyan -> Blue -> Magenta -> Red)
            t = level / 100.0
            h = t * 6.0
            x = int(255 * (1.0 - abs(h % 2.0 - 1.0)))
            if h < 1:
                r, g, b = 255, x, 0
            elif h < 2:
                r, g, b = x, 255, 0
            elif h < 3:
                r, g, b = 0, 255, x
            elif h < 4:
                r, g, b = 0, x, 255
            elif h < 5:
                r, g, b = x, 0, 255
            else:
                r, g, b = 255, 0, x
        elif template == "sunset":
            # Orange (255, 100, 0) -> Yellow (255, 230, 0) -> Red (255, 0, 0)
            if level <= 50:
                t = level / 50.0
                r = 255
                g = 100 + int(130 * t)
                b = 0
            else:
                t = (level - 50) / 50.0
                r = 255
                g = int(230 * (1.0 - t))
                b = 0
        else:  # "gradient" (Default)
            if level <= 30:
                # Blue (0, 0, 255) to Green (0, 255, 0)
                t = level / 30.0
                r = 0
                g = int(255 * t)
                b = int(255 * (1.0 - t))
            elif level <= 70:
                # Green (0, 255, 0) to Yellow (255, 255, 0)
                t = (level - 30) / 40.0
                r = int(255 * t)
                g = 255
                b = 0
            else:
                # Yellow (255, 255, 0) to Red (255, 0, 0)
                t = (level - 70) / 30.0
                r = 255
                g = int(255 * (1.0 - t))
                b = 0

        self._send({
            "method": "setPilot",
            "params": {
                "state": True,
                "r": r,
                "g": g,
                "b": b,
                "dimming": dimming
            }
        })