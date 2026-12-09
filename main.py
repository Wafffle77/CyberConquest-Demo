from fastapi import FastAPI, Path, Body
from typing import Annotated
from pydantic import BaseModel
from enum import Enum
import board, adafruit_motorkit
from datetime import datetime
import time

import busio
import digitalio

import hardware
from contextlib import asynccontextmanager

# Request

class CrossingGuardRequest(BaseModel):
    position: hardware.CrossingGuardPosition

class TrafficLightRequest(BaseModel):
    color: hardware.TrafficLightColor

class TrainSpeedRequest(BaseModel):
    train_speed: int # 0 to 100

class CraneRequest(BaseModel):
    crane_direction: hardware.CraneDirection


# Response

class StateResponse(BaseModel):
    crossing_guard_back: hardware.CrossingGuardPosition
    crossing_guard_front: hardware.CrossingGuardPosition
    traffic_light_back: hardware.TrafficLightColor
    traffic_light_front: hardware.TrafficLightColor
    train_speed: int
    crane_direction: hardware.CraneDirection

# State

def to_response() -> StateResponse:
    return StateResponse(
        crossing_guard_back=cg1.get(),
        crossing_guard_front=cg2.get(),
        traffic_light_back=tl1.get(),
        traffic_light_front=tl2.get(),
        train_speed=train.get_speed(),
        crane_direction=crane.get_direction(),
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    global i1, i2, tl1, tl2, cg1, cg2, wm1, train, crane, cars
    mk = adafruit_motorkit.MotorKit()

    nfc_shutoff = digitalio.DigitalInOut(board.D25)
    nfc_shutoff.direction = digitalio.Direction.OUTPUT
    while True:
        try:
            i2c1 = busio.I2C(board.SCL, board.SDA)
            i2c2 = busio.I2C(board.D1, board.D0)
            i1 = hardware.Intersection(i2c2,i2c1)
            i2 = hardware.ReverseIntersection(i1)
            break
        except Exception as e:
            print(datetime.now(), "resetting nfc:",e)
            nfc_shutoff.value = True
            time.sleep(1)
            nfc_shutoff.value = False
            time.sleep(1)

    tl1 = hardware.TrafficLight(board.D6, board.D26, board.D19, i1)
    tl2 = hardware.TrafficLight(board.D16, board.D20, board.D21, i2)
    cg1 = hardware.CrossingGuard(board.D23, 90, 100, i1)
    cg2 = hardware.CrossingGuard(board.D13, 90, 180, i2)
    wm1 = hardware.Windmill(mk.motor1)
    # wm2 = hardware.Windmill(mk.motor2)
    train = hardware.Train(mk.motor3)
    crane = hardware.Crane(mk.motor2, board.D27, 50)
    cars = hardware.Cars(board.D18, 155, {31: [tl2,cg2], 85: [tl1,cg1], 145: [tl2,cg2]})
    yield
    tl1.set(hardware.TrafficLightColor.RED)
    tl2.set(hardware.TrafficLightColor.RED)
    cg1.down()
    cg2.down()
    wm1.stop()
    train.stop()
    crane.stop()
 
# FastAPI

app: FastAPI = FastAPI(lifespan=lifespan)

app.frontend("/", directory="./frontend")

@app.get("/state", response_model=StateResponse)
def get_state():
    return to_response()

@app.put("/train", response_model=StateResponse)
def set_train_speed(req: TrainSpeedRequest):
    train.set_speed(req.train_speed)
    return to_response()

@app.put("/crane", response_model=StateResponse)
def set_crane(req: CraneRequest):
    crane.move(req.crane_direction)
    # if req.crane_direction != crane.get_direction():
    #     crane.switch_direction()
    return to_response()

@app.put("/crossing_guards/{crossing_guard}", response_model=StateResponse)
def set_crossing_guards(body: Annotated[CrossingGuardRequest, Body()], crossing_guard: Annotated[str, Path(title="crossing_guard")]):
    print(body.position, crossing_guard)
    {
        "crossingGuardBack": cg1,
        "crossingGuardFront": cg2,
    }[crossing_guard].set(body.position)
    return to_response()

@app.put("/traffic_lights/{traffic_light}", response_model=StateResponse)
def set_traffic_lights(body: Annotated[TrafficLightRequest, Body()], traffic_light: Annotated[str, Path(title="traffic_light")]):
    print(body.color, traffic_light)
    {
        "trafficLightBack": tl1,
        "trafficLightFront": tl2,
    }[traffic_light].set(body.color)
    return to_response()
