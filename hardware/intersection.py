import asyncio
from asyncio.futures import Future
from threading import Thread
import time

from .demo_object import DemoObject

import busio

from adafruit_blinka.microcontroller.generic_linux.raspberry_pi_pin import Pin
from adafruit_pn532.adafruit_pn532 import MIFARE_CMD_AUTH_B
from adafruit_pn532.i2c import PN532_I2C

# from .train import Train
# from .crossing_guard import CrossingGuard
# from .traffic_light import TrafficLight
# from .cars import Cars

class Intersection(DemoObject):
    _enter_bus: busio.I2C
    _enter_pn532: PN532_I2C
    _exit_bus: busio.I2C
    _exit_pn532: PN532_I2C
    _closed: bool
    _loop: asyncio.AbstractEventLoop
    _entered_futures: list[asyncio.Future[None]]
    _exited_futures: list[asyncio.Future[None]]
    _read_thread: Thread

    def __init__(self, enter_bus: busio.I2C, exit_bus: busio.I2C):
        super().__init__()
        self._enter_bus = enter_bus
        self._enter_pn532 = PN532_I2C(self._enter_bus)
        self._enter_pn532.reset()
        self._enter_pn532.SAM_configuration()

        self._exit_bus = exit_bus
        self._exit_pn532 = PN532_I2C(self._exit_bus)
        self._exit_pn532.reset()
        self._exit_pn532.SAM_configuration()

        self._closed = False

        self._loop = asyncio.get_event_loop()
        self._entered_futures = []
        self._exited_futures = []

        def read_thread(reader: PN532_I2C, fq: list[asyncio.Future[None]]):
            while True:
                uid = None
                while uid is None:
                    try:
                        uid = reader.read_passive_target(timeout=0.5)
                    except Exception as e:
                        print(e)
                        reader.reset()
                        time.sleep(1)
                    # print("Reading")
                # print(uid)
                for f in fq:
                    f.set_result(None)
                fq.clear()

        self._enter_thread = Thread(target=read_thread, args=(self._enter_pn532, self._entered_futures), daemon=True)
        self._enter_thread.start()
        self._exit_thread = Thread(target=read_thread, args=(self._exit_pn532, self._exited_futures), daemon=True)
        self._exit_thread.start()

    def entered(self) -> asyncio.Future[None]:
        ret = self._loop.create_future()
        self._entered_futures.append(ret)
        self._closed = True
        return ret

    def exited(self) -> asyncio.Future[None]:
        ret = self._loop.create_future()
        self._exited_futures.append(ret)
        self._closed = False
        return ret

    def closed(self) -> bool:
        return self._closed

class ReverseIntersection:
    def __init__(self, i: Intersection):
        self._i = i
    def entered(self) -> Future[None]:
        return self._i.exited()
    def exited(self) -> Future[None]:
        return self._i.entered()
    def closed(self) -> bool:
        return not self._i.closed()