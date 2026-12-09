import asyncio
import enum
import digitalio
from adafruit_motor.motor import DCMotor
from adafruit_blinka.microcontroller.generic_linux.raspberry_pi_pin import Pin

from datetime import datetime, timedelta

from .demo_object import DemoObject

class CraneDirection(enum.Enum):
    UP = "up"
    DOWN = "down"
    STOP = "stop"

class Crane(DemoObject):
    _motor: DCMotor
    _limit_switch: digitalio.DigitalInOut
    _speed: int # 0 to 100
    _direction: CraneDirection

    def __init__(self, motor: DCMotor, limit_switch: Pin, speed: int):
        self._limit_switch = digitalio.DigitalInOut(limit_switch)
        self._limit_switch.direction = digitalio.Direction.INPUT
        self._limit_switch.pull = digitalio.Pull.UP
        self._motor = motor
        self._speed = speed
        self._duty_cycle: timedelta = timedelta(seconds=1)
        self._last_switch_hit = datetime.now()
        self._direction = CraneDirection.UP
        self.move(CraneDirection.UP)
        super().__init__()

    async def _loop_handler(self) -> None:
        cur_state = False
        while True:
            old_state = cur_state
            cur_state = self._limit_switch.value
            if cur_state < old_state:
                self.switch_direction()
                last_duty_cycle = datetime.now() - self._last_switch_hit
                self._duty_cycle = (self._duty_cycle + last_duty_cycle) / 2
            await asyncio.sleep(0.2)

    def stop(self):
        self._direction = CraneDirection.STOP
        self._motor.throttle = 0

    def move(self, direction: CraneDirection):
        self._direction = direction
        if self._direction == CraneDirection.UP:
            self._motor.throttle = self._speed / 100
        elif self._direction == CraneDirection.DOWN:
            self._motor.throttle = self._speed / -100
        elif self._direction == CraneDirection.STOP:
            self.stop()

    def switch_direction(self) -> None:
        if self._direction == CraneDirection.UP:
            self.move(CraneDirection.DOWN)
        elif self._direction == CraneDirection.DOWN:
            self.move(CraneDirection.UP)

    def get_direction(self) -> CraneDirection:
        return self._direction