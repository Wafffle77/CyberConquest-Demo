import enum
import digitalio

from .demo_object import DemoObject
from .intersection import Intersection

class TrafficLightColor(enum.Enum):
    RED = "red"
    GREEN = "green"
    YELLOW = "yellow"

class TrafficLight(DemoObject):
    _red_led_port:    digitalio.DigitalInOut
    _green_led_port:  digitalio.DigitalInOut
    _yellow_led_port: digitalio.DigitalInOut
    intersection: Intersection

    def __init__(self, red_pin: int, yellow_pin: int, green_pin: int, intersection: Intersection):
        self._red_led_port = digitalio.DigitalInOut(red_pin)
        self._red_led_port.direction = digitalio.Direction.OUTPUT
        self._yellow_led_port = digitalio.DigitalInOut(yellow_pin)
        self._yellow_led_port.direction = digitalio.Direction.OUTPUT
        self._green_led_port = digitalio.DigitalInOut(green_pin)
        self._green_led_port.direction = digitalio.Direction.OUTPUT
        self.intersection = intersection
        if self not in intersection.traffic_light:
            intersection.traffic_light.append(self)
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            await self.intersection.entered()
            self.set(TrafficLightColor.RED)
            await self.intersection.exited()
            self.set(TrafficLightColor.GREEN)

    def set(self, color: TrafficLightColor):
        ...

    def get(self) -> TrafficLightColor:
        ...
