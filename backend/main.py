from fastapi import FastAPI
from pydantic import BaseModel
from enum import Enum



# Enums

class TrafficLightColor(Enum):
    RED = "red"
    GREEN = "green"
    YELLOW = "yellow"

class CrossingGuardPosition(Enum):
    UP = "up"
    DOWN = "down"

class CraneDirection(Enum):
    UP = "up"
    DOWN = "down"



# Request

class CrossingGuardRequest(BaseModel):
    crossing_guards: list[CrossingGuardPosition]

class TrafficLightRequest(BaseModel):
    traffic_lights: list[TrafficLightColor]

class TrainSpeedRequest(BaseModel):
    train_speed: int # 0 to 100

class CraneRequest(BaseModel):
    crane_speed: int # 0 to 100
    crane_direction: CraneDirection



# Response

class StateResponse(BaseModel):
    crossing_guards: list[CrossingGuardPosition]
    traffic_lights: list[TrafficLightColor]
    train_speed: int
    crane_speed: int # 0 to 100
    crane_direction: CraneDirection



# State

class SystemState:
    def __init__(self):
        self.train_speed = 0
        self.crane_speed = 0
        self.crane_direction = CraneDirection.UP
        self.crossing_guards = [CrossingGuardPosition.UP]
        self.traffic_lights = [TrafficLightColor.RED]

    def to_response(self) -> StateResponse:
        return StateResponse(
            crossing_guards=self.crossing_guards,
            traffic_lights=self.traffic_lights,
            train_speed=self.train_speed,
            crane_speed=self.crane_speed,
            crane_direction=self.crane_direction,
        )

state = SystemState()



# FastAPI

app = FastAPI()

@app.get("/state", response_model=StateResponse)
def get_state():
    return state.to_response()

@app.put("/train", response_model=StateResponse)
def set_train_speed(req: TrainSpeedRequest):
    state.train_speed = req.train_speed
    return state.to_response()

@app.put("/crane", response_model=StateResponse)
def set_crane(req: CraneRequest):
    state.crane_speed = req.crane_speed
    state.crane_direction = req.crane_direction
    return state.to_response()

@app.put("/crossing_guards", response_model=StateResponse)
def set_crossing_guards(req: CrossingGuardRequest):
    state.crossing_guards = req.crossing_guards
    return state.to_response()

@app.put("/traffic_lights", response_model=StateResponse)
def set_traffic_lights(req: TrafficLightRequest):
    state.traffic_lights = req.traffic_lights
    return state.to_response()
