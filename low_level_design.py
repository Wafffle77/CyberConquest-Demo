import enum, asyncio, datetime, _asyncio
from dataclasses import dataclass


import digitalio
from aiohttp import ClientSession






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