import enum
import pwmio
from adafruit_motor import servo

from .demo_object import DemoObject
from .intersection import Intersection

from adafruit_blinka.microcontroller.generic_linux.raspberry_pi_pin import Pin

class CrossingGuardPosition(enum.Enum):
    UP = "up"
    DOWN = "down"

class CrossingGuard(DemoObject):
    _pwm: pwmio.PWMOut
    _servo: servo.Servo

    _cur_position: CrossingGuardPosition
    up_position: float
    down_position: float
    intersection: Intersection

    def __init__(self, pin: Pin, up_position: float, down_position: float, intersection: Intersection):
        self._pwm = pwmio.PWMOut(pin, duty_cycle=2 ** 15, frequency=50)
        self._servo = servo.Servo(self._pwm)
        self.up_position = up_position
        self.down_position = down_position
        self.intersection = intersection
        self.up()
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            await self.intersection.entered()
            self.down()
            await self.intersection.exited()
            self.up()

    def up(self):
        self.set(CrossingGuardPosition.UP)

    def down(self):
        self.set(CrossingGuardPosition.DOWN)

    def set(self, pos: CrossingGuardPosition):
        match pos:
            case CrossingGuardPosition.UP:
                self._servo.angle = self.up_position
            case CrossingGuardPosition.DOWN:
                self._servo.angle = self.down_position
            case _:
                raise ValueError("Invalid position", pos)
        self._cur_position = pos

    def get(self) -> CrossingGuardPosition:
        return self._cur_position

    def blocked(self) -> bool:
        return self.get() == CrossingGuardPosition.DOWN