import enum

from .demo_object import DemoObject
from .intersection import Intersection

class CrossingGuardPosition(enum.Enum):
    UP = "up"
    DOWN = "down"

class CrossingGuard(DemoObject):
    _servo_port: int

    _cur_position: CrossingGuardPosition
    up_position: int
    down_position: int
    intersection: Intersection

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
        ...
        self._cur_position = pos

    def get(self) -> CrossingGuardPosition:
        return self._cur_position