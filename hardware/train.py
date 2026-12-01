import asyncio
from datetime import datetime

from .demo_object import DemoObject
from .intersection import Intersection

class Train(DemoObject):
    _motor_port: int

    intersections: list[Intersection]
    _last_intersection: Intersection
    _last_crossing_time: datetime
    _speed: int # 0 to 100

    # async def _loop_handler(self) -> None:
    #     pass

    def speed(self, val: int) -> None:
        ...

    def get_speed(self) -> int:
        ...

    def stop(self) -> None:
        ...

    def last_crossing(self) -> tuple[datetime, Intersection]:
        ...

    def crossing(self) -> asyncio.Future[Intersection]:
        ...
