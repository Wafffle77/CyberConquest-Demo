import enum
import digitalio
import board

from adafruit_blinka.microcontroller.generic_linux.raspberry_pi_pin import Pin

from .demo_object import DemoObject
from .intersection import Intersection

class TrafficLightColor(enum.Enum):
    RED = "red"
    YELLOW = "yellow"
    GREEN = "green"

class TrafficLight(DemoObject):
    _red_led_port:    digitalio.DigitalInOut
    _green_led_port:  digitalio.DigitalInOut
    _yellow_led_port: digitalio.DigitalInOut
    _color: TrafficLightColor
    intersection: Intersection

    def __init__(self, red_pin: Pin, yellow_pin: Pin, green_pin: Pin, intersection: Intersection):
        self._red_led_port = digitalio.DigitalInOut(red_pin)
        self._red_led_port.direction = digitalio.Direction.OUTPUT
        self._yellow_led_port = digitalio.DigitalInOut(yellow_pin)
        self._yellow_led_port.direction = digitalio.Direction.OUTPUT
        self._green_led_port = digitalio.DigitalInOut(green_pin)
        self._green_led_port.direction = digitalio.Direction.OUTPUT
        self.intersection = intersection
        # if self not in intersection.traffic_light:
        #     intersection.traffic_light.append(self)
        self.set(TrafficLightColor.GREEN)
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            await self.intersection.entered()
            self.set(TrafficLightColor.RED)
            await self.intersection.exited()
            self.set(TrafficLightColor.GREEN)

    def set(self, color: TrafficLightColor):
        if color not in TrafficLightColor:
            raise ValueError("Invalid color",color)
        self._red_led_port.value = color == TrafficLightColor.RED
        self._green_led_port.value = color == TrafficLightColor.GREEN
        self._yellow_led_port.value = color == TrafficLightColor.YELLOW
        self._color = color

    def get(self) -> TrafficLightColor:
        return self._color

    def blocked(self) -> bool:
        return self.get() == TrafficLightColor.RED