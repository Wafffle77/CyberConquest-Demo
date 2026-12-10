from .demo_object import DemoObject
import aiohttp, asyncio
from adafruit_motor.motor import DCMotor, SLOW_DECAY
import json, pathlib, tempfile, datetime
import random


async def get_wind_speed():
    tmp = pathlib.Path(tempfile.gettempdir())
    print(tmp)
    try:
        with open(tmp / "weather_cache.json") as f:
            body = json.load(f)
        cache_time = datetime.datetime.fromisoformat(body["properties"]["timestamp"])
        wind_speed = int(body["properties"]["windSpeed"]["value"])
    except FileNotFoundError:
        cache_time = datetime.datetime.fromtimestamp(0)
        wind_speed = 15

    if (datetime.datetime.now() - cache_time).total_seconds() > 300:
        async with aiohttp.ClientSession() as client:
            resp = await client.get("https://api.weather.gov/stations/KMDS/observations/latest")
        if resp.ok:
            body = await resp.json()
            wind_speed = int(body["properties"]["windSpeed"]["value"])

            with open(tmp / "weather_cache.json", "w") as f:
                json.dump(body, f)
    return wind_speed

class Windmill(DemoObject):
    _motor: DCMotor
    _speed: int # 0 to 100

    def __init__(self, motor: DCMotor):
        self._motor = motor
        self._motor.decay_mode = SLOW_DECAY
        self._speed = 0
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            for i in range(100,0,-20):
                self.spin(i)
                await asyncio.sleep(10/i)
            self.stop()
            await asyncio.sleep(random.randint(13,27))

    def spin(self, speed: int) -> None:
        if speed < 0:
            speed = 0
        if speed >= 100:
            speed = 99
        self._speed = speed
        self._motor.throttle = speed / 100.0

    def stop(self) -> None:
        self._speed = 0
        self._motor.throttle = 0

    def get_speed(self) -> int:
        return self._speed