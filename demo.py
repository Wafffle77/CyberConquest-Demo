import board, adafruit_motorkit
from datetime import datetime
import asyncio

import busio
import digitalio

import hardware
from dataclasses import dataclass

@dataclass
class Demo:
    intersection_front: hardware.Intersection|hardware.ReverseIntersection
    intersection_back: hardware.Intersection|hardware.ReverseIntersection
    traffic_light_back: hardware.TrafficLight
    traffic_light_front: hardware.TrafficLight
    crossing_guard_back: hardware.CrossingGuard
    crossing_guard_front: hardware.CrossingGuard
    windmill: hardware.Windmill
    train: hardware.Train
    crane: hardware.Crane
    cars: hardware.Cars
    _stopped: bool = False

    def stop(self):
        if self._stopped: return
        self.traffic_light_back.set(hardware.TrafficLightColor.RED)
        self.traffic_light_front.set(hardware.TrafficLightColor.RED)
        self.crossing_guard_back.down()
        self.crossing_guard_front.down()
        self.windmill.stop()
        self.train.stop()
        self.crane.stop()
        self._stopped = True

    def __del__(self):
        self.stop()

async def init_demo():
    mk = adafruit_motorkit.MotorKit()
    nfc_shutoff = digitalio.DigitalInOut(board.D25)
    nfc_shutoff.direction = digitalio.Direction.OUTPUT
    while True:
        try:
            i2c1 = busio.I2C(board.SCL, board.SDA)
            i2c2 = busio.I2C(board.D1, board.D0)
            intersection_back = hardware.Intersection(i2c1,i2c2)
            intersection_front = hardware.ReverseIntersection(intersection_back)
            break
        except Exception as e:
            print(datetime.now(), "resetting nfc:",e)
            nfc_shutoff.value = True
            await asyncio.sleep(1)
            nfc_shutoff.value = False
            await asyncio.sleep(1)
    traffic_light_back    = hardware.TrafficLight(board.D6, board.D26, board.D19, intersection_front)
    traffic_light_front   = hardware.TrafficLight(board.D16, board.D20, board.D21, intersection_back)
    crossing_guard_back   = hardware.CrossingGuard(board.D24, 90, 180, intersection_front)
    crossing_guard_front  = hardware.CrossingGuard(board.D13, 90, 180, intersection_back)
    return Demo(
        intersection_back     = intersection_back,
        intersection_front    = intersection_front,
        traffic_light_back    = traffic_light_back,
        traffic_light_front   = traffic_light_front,
        crossing_guard_back   = crossing_guard_back,
        crossing_guard_front  = crossing_guard_front,
        windmill              = hardware.Windmill(mk.motor1),
        train                 = hardware.Train(mk.motor3),
        crane                 = hardware.Crane(mk.motor2, board.D27, 40),
        cars                  = hardware.Cars(board.D18, 155, {
            31:  [traffic_light_front, crossing_guard_front],
            85:  [traffic_light_back,  crossing_guard_back],
            145: [traffic_light_front, crossing_guard_front]}
        ),
    )