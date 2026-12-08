from fastapi import FastAPI
from pydantic import BaseModel
from enum import Enum
import board, adafruit_motorkit
from datetime import datetime
import time

import busio
import digitalio

import hardware



# Request

class CrossingGuardRequest(BaseModel):
    crossing_guards: list[hardware.CrossingGuardPosition]

class TrafficLightRequest(BaseModel):
    traffic_lights: list[hardware.TrafficLightColor]

class TrainSpeedRequest(BaseModel):
    train_speed: int # 0 to 100

class CraneRequest(BaseModel):
    crane_direction: hardware.CraneDirection



# Response

class StateResponse(BaseModel):
    crossing_guards: list[hardware.CrossingGuardPosition]
    traffic_lights: list[hardware.TrafficLightColor]
    train_speed: int
    crane_direction: hardware.CraneDirection



# State

def to_response() -> StateResponse:
    return StateResponse(
        crossing_guards=[cg1.get(), cg2.get()],
        traffic_lights=[tl1.get(), tl2.get()],
        train_speed=train.get_speed(),
        crane_direction=crane.get_direction(),
    )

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
cars = hardware.Cars(board.D18, 155, {31: i1, 60: i2})
 


# FastAPI

app: FastAPI = FastAPI()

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
    if req.crane_direction != crane.get_direction():
        crane.switch_direction()
    return to_response()

@app.put("/crossing_guards", response_model=StateResponse)
def set_crossing_guards(req: CrossingGuardRequest):
    cg1.set(req.crossing_guards[0])
    cg2.set(req.crossing_guards[1])
    return to_response()

@app.put("/traffic_lights", response_model=StateResponse)
def set_traffic_lights(req: TrafficLightRequest):
    tl1.set(req.traffic_lights[0])
    tl2.set(req.traffic_lights[1])
    return to_response()
