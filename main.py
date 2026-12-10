from fastapi import FastAPI, Path, Body
from typing import Annotated
from pydantic import BaseModel
from enum import Enum
import board, adafruit_motorkit
from datetime import datetime, timedelta
import time

import busio
import digitalio

import hardware
from demo import init_demo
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
    global demo
    return StateResponse(
        crossing_guard_back=demo.crossing_guard_back.get(),
        crossing_guard_front=demo.crossing_guard_front.get(),
        traffic_light_back=demo.traffic_light_back.get(),
        traffic_light_front=demo.traffic_light_front.get(),
        train_speed=demo.train.get_speed(),
        crane_direction=demo.crane.get_direction(),
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    global demo
    demo = await init_demo()
    last_intersection_time = datetime.now()
    while True:
        if demo.train.get_speed() != 0:
            if demo.intersection_back.closed():
                last_intersection_time = datetime.now() 
            elif datetime.now() - last_intersection_time > timedelta(minutes=5):
                error
        await asyncio.sleep(2)
    yield
    demo.stop()
 
# FastAPI

app: FastAPI = FastAPI(lifespan=lifespan)

app.frontend("/", directory="./frontend")

@app.get("/state", response_model=StateResponse)
def get_state():
    return to_response()

@app.put("/train", response_model=StateResponse)
def set_train_speed(req: TrainSpeedRequest):
    demo.train.set_speed(req.train_speed)
    return to_response()

@app.put("/crane", response_model=StateResponse)
def set_crane(req: CraneRequest):
    demo.crane.move(req.crane_direction)
    # if req.crane_direction != crane.get_direction():
    #     crane.switch_direction()
    return to_response()

@app.put("/crossing_guards/{crossing_guard}", response_model=StateResponse)
def set_crossing_guards(body: Annotated[CrossingGuardRequest, Body()], crossing_guard: Annotated[str, Path(title="crossing_guard")]):
    # print(body.position, crossing_guard)
    {
        "crossingGuardBack": demo.crossing_guard_back,
        "crossingGuardFront": demo.crossing_guard_front,
    }[crossing_guard].set(body.position)
    return to_response()

@app.put("/traffic_lights/{traffic_light}", response_model=StateResponse)
def set_traffic_lights(body: Annotated[TrafficLightRequest, Body()], traffic_light: Annotated[str, Path(title="traffic_light")]):
    # print(body.color, traffic_light)
    {
        "trafficLightBack": demo.traffic_light_back,
        "trafficLightFront": demo.traffic_light_front,
    }[traffic_light].set(body.color)
    return to_response()

@app.get("/reset_nfc")
def reset_nfc_handler():
    demo.intersection_back.reset_nfc()