from .demo_object import DemoObject
import aiohttp, asyncio
import json, pathlib, tempfile, datetime

async def get_wind_speed(client: aiohttp.ClientSession = aiohttp.ClientSession()):
    tmp = pathlib.Path(tempfile.gettempdir())
    try:
        with open(tmp / "weather_cache.json") as f:
            body = json.load(f)
        cache_time = datetime.datetime.fromisoformat(body["properties"]["timestamp"])
        wind_speed = int(body["properties"]["windSpeed"]["value"])
    except FileNotFoundError:
        cache_time = datetime.datetime.fromtimestamp(0)
        wind_speed = 15

    if (datetime.datetime.now() - cache_time).total_seconds() > 300:
        resp = await client.get("https://api.weather.gov/stations/KMDS/observations/latest")
        if resp.ok:
            body = await resp.json()
            wind_speed = int(body["properties"]["windSpeed"]["value"])

            with open(tmp / "weather_cache.json", "w") as f:
                json.dump(body, f)
    return wind_speed
        
class Windmill(DemoObject):
    _motor: int
    _speed: int # 0 to 100

    def __init__(self, motor_port: int):
        self._motor = motor_port
        super().__init__()

    async def _loop_handler(self) -> None:
        while True:
            wind_speed = await get_wind_speed()
            self.spin(wind_speed)
            await asyncio.sleep(1800)

    def spin(self, speed: int) -> None:
        ...

    def stop(self) -> None:
        ...
