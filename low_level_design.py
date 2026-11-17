import enum, asyncio, datetime, _asyncio

class DemoObject:
    _loop_handler_task: _asyncio.Task[None]

    def __init__(self):
        self._loop_handler_task = asyncio.Task(self._loop_handler())

    def __del__(self):
        self._loop_handler_task.cancel()

    async def _loop_handler(self) -> None:
        '''
        Runs in the background and is responsible for managing the demo object.
        e.g. Switching crane direction, simulating wind speed changes, etc.
        '''
        ...

class Intersection:
    _nfc_reader_enter_port: int
    _nfc_reader_exit_port: int
    _is_active: bool

    train: Train
    crossing_guard: list[CrossingGuard]
    traffic_light: list[TrafficLight]
    cars: Cars
    car_position: int

class Train(DemoObject):
    _motor_port: int

    intersections: list[Intersection]
    _last_intersection: Intersection
    _last_crossing_time: datetime.datetime
    _speed: int # 0 to 100

    def speed(self, val: int) -> None:
        ...

    def get_speed(self) -> int:
        ...

    def stop(self) -> None:
        ...

    def last_crossing(self) -> tuple[datetime.datetime, Intersection]:
        ...

    def crossing(self) -> asyncio.Future[Intersection]:
        ...

class Car:
    position: int
    length: int
    color: tuple[float,float,float]

class Cars(DemoObject):
    _led_strip_port: int
    positions: list[Car] # list of car tuples
    intersections: list[Intersection]

    def speed(self, val: float) -> None:
        ...

    def emit(self, length: int) -> None:
        ...

    def step(self):
        ...

class CrossingGuardPosition(enum.Enum):
    UP = "up"
    DOWN = "down"

class CrossingGuard(DemoObject):
    _servo_port: int

    _cur_position: CrossingGuardPosition
    up_position: int
    down_position: int
    intersections: list[Intersection]

    def up(self):
        ...

    def down(self):
        ...

    def set(self, pos: CrossingGuardPosition):
        ...

    def get(self) -> CrossingGuardPosition:
        ...

class TrafficLightColor(enum.Enum):
    RED = "red"
    GREEN = "green"
    YELLOW = "yellow"

class TrafficLight(DemoObject):
    _red_led_port:    int
    _green_led_port:  int
    _yellow_led_port: int
    intersections: list[Intersection]

    def set(self, color: TrafficLightColor):
        ...

    def get(self) -> TrafficLightColor:
        ...

class CraneDirection(enum.Enum):
    UP = "up"
    DOWN = "down"

class Crane(DemoObject):
    _motor_port: int
    _limit_switch_port: int
    _speed: int # 0 to 100
    _direction: CraneDirection

    def stop(self):
        ...

    def move(self, direction: CraneDirection):
        ...

    def switch_direction(self) -> None:
        ...

    def get_direction(self) -> CraneDirection:
        ...

class Windmill(DemoObject):
    _motor_port: int
    _speed: int # 0 to 100

    def spin(self, speed: int) -> None:
        ...

    def stop(self) -> None:
        ...

# These are request objects that the backend and frontend use to communicate

class StateResponse:
    crossing_guards: list[CrossingGuardPosition]
    traffic_lights: list[TrafficLightColor]
    train_speed: int
    crane_speed: int # 0 to 100
    crane_direction: CraneDirection

class CrossingGuardRequest:
    crossing_guards: list[CrossingGuardPosition]

class TrafficLightRequest:
    traffic_lights: list[TrafficLightColor]

class TrainSpeedRequest:
    train_speed: int # 0 to 100

class CraneRequest:
    crane_speed: int # 0 to 100
    crane_direction: CraneDirection