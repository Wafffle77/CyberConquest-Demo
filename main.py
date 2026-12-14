from fastapi import FastAPI, Path, Body
from typing import Annotated
from pydantic import BaseModel
from enum import Enum
import board, adafruit_motorkit
from datetime import datetime, timedelta
import time, random, asyncio

import busio
import digitalio

import hardware
from demo import init_demo
import notifications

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
        train_speed=(demo.train.get_speed()-50)*2,
        crane_direction=demo.crane.get_direction(),
    )

async def train_watcher():
    await asyncio.sleep(30)
    last_intersection_time = datetime.now()
    last_notification = datetime.fromtimestamp(0)
    cur_state = demo.intersection_back.closed()

    while True:
        last_state = cur_state
        cur_state = demo.intersection_back.closed()
        if demo.train.get_speed() != 0:
            if last_state != cur_state:
                last_intersection_time = datetime.now()
            elif all((
                last_intersection_time < datetime.now()-timedelta(minutes=5),
                demo.train.get_speed() != 0,
                last_notification < datetime.now()-timedelta(hours=2),
            )):
                last_notification = datetime.now()
                await notifications.log_and_notify(f"BREAKING NEWS: Train has (likely) derailed. {random.randint(5,10)} civilians dead.")
                demo.train.stop()
        await asyncio.sleep(2)

async def crane_watcher():
    await asyncio.sleep(30)
    last_notification = datetime.fromtimestamp(0)
    while True:
        if all((demo.crane.get_direction() != hardware.CraneDirection.STOP,
               demo.crane.last_switch_hit < datetime.now()-timedelta(minutes=2),
               last_notification < datetime.now()-timedelta(hours=2)
            )):
            last_notification = datetime.now()
            await notifications.log_and_notify(f"BREAKING NEWS: Crane has collapsed. {random.randint(5,10)} civilians dead.")
            demo.crane.stop()
        await asyncio.sleep(30)

last_state_request = datetime.now()
async def activity_watcher():
    while True:
        if last_state_request < datetime.now() - timedelta(minutes=15):
            demo.train.stop()
            demo.crane.stop()
        await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global demo
    demo = await init_demo()
    train_watcher_task = asyncio.create_task(train_watcher())
    crane_watcher_task = asyncio.create_task(crane_watcher())
    activity_watcher_task = asyncio.create_task(activity_watcher())
    await notifications.notify("Demo Started!")
    yield
    train_watcher_task.cancel()
    crane_watcher_task.cancel()
    activity_watcher_task.cancel()
    demo.stop()
 
# FastAPI

app: FastAPI = FastAPI(lifespan=lifespan)

app.frontend("/", directory="./frontend")

@app.get("/state", response_model=StateResponse)
def get_state():
    global last_state_request
    last_state_request = datetime.now()
    return to_response()

@app.put("/train", response_model=StateResponse)
def set_train_speed(req: TrainSpeedRequest):
    if req.train_speed < 15:
        demo.train.stop()
    else:
        demo.train.set_speed(int(req.train_speed * 0.5)+50)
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