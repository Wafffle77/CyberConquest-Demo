from dataclasses import dataclass

from .demo_object import DemoObject
from .intersection import Intersection

@dataclass
class Car:
    position: int
    length: int
    color: tuple[float,float,float]

class Cars(DemoObject):
    _led_strip_port: int
    positions: list[Car] # list of car tuples
    intersections: list[Intersection]

    async def _loop_handler(self) -> None:
        ...
        # for c in self.positions:
        #     ... # Move cars

    def speed(self, val: float) -> None:
        ...

    def emit(self, length: int) -> None:
        ...

    def step(self):
        ...
