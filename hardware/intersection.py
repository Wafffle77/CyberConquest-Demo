import asyncio

# from .train import Train
# from .crossing_guard import CrossingGuard
# from .traffic_light import TrafficLight
# from .cars import Cars

class Intersection:
    _nfc_reader_enter_port: int
    _nfc_reader_exit_port: int
    _is_active: bool

    async def entered(self) -> None:
        await asyncio.sleep(30)

    async def exited(self) -> None:
        await asyncio.sleep(30)