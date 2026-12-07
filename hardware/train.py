import asyncio
from datetime import datetime
from adafruit_motor.motor import DCMotor

from .demo_object import DemoObject
from .intersection import Intersection

class Train(DemoObject):
    _motor_port: DCMotor

    intersections: list[Intersection]
    _last_intersection: Intersection
    _last_crossing_time: datetime
    _speed: int # 0 to 100

    def __init__(self, motor: DCMotor, intersections: list[Intersection]):
        self._motor = motor
        self._speed = 0
        self.intersections = intersections
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            await asyncio.sleep(3600*24*365)

    def set_speed(self, val: int) -> None:
        if val < 0:
            val = 0
        if val > 100:
            val = 100
        self._motor.throttle = val / -100.0
        self._speed = val

    def get_speed(self) -> int:
        return self._speed

    def stop(self) -> None:
        self.set_speed(0)

    def last_crossing(self) -> tuple[datetime, Intersection]:
        ...

    def crossing(self) -> asyncio.Future[Intersection]:
        ...
