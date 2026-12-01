# from .train import Train
# from .crossing_guard import CrossingGuard
# from .traffic_light import TrafficLight
# from .cars import Cars

class Intersection:
    _nfc_reader_enter_port: int
    _nfc_reader_exit_port: int
    _is_active: bool

    train: Train
    crossing_guard: list[CrossingGuard]
    traffic_light: list[TrafficLight]
    cars: Cars
    car_position: int

    async def entered(self) -> None:
        ...

    async def exited(self) -> None:
        ...