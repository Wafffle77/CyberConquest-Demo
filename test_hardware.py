import asyncio
import board, adafruit_motorkit
import busio
import digitalio

from datetime import datetime

import hardware
from demo import init_demo
from adafruit_blinka.microcontroller.generic_linux.raspberry_pi_pin import Pin


SINGLE_TEST_OVERRIDE = None
# SINGLE_TEST_OVERRIDE = "long wait"

async def test_traffic_lights(tl: hardware.TrafficLight):
    print("Cycling...")
    for _ in range(3):
        for color in hardware.TrafficLightColor:
            print("Turning",color.value)
            tl.set(color)
            await asyncio.sleep(1)
    print("Finished Cycle")

async def test_crossing_guard(cg: hardware.CrossingGuard):
    print("Flipping")
    for _ in range(3):
        for pos in hardware.CrossingGuardPosition:
            print("Setting",pos.value)
            cg.set(pos)
            await asyncio.sleep(1)
    print("Finished Flip")

async def test_windmill(wm: hardware.Windmill):
    print("Waiting for wind speed:",wm.get_speed())
    for i in range(5):
        await asyncio.sleep(1)
        print(4-i,sep='\r         ')
    for s in (0,100,33,67,420):
        print("Spinning @",s)
        wm.spin(s)
        await asyncio.sleep(1)
        print("Stopping")
        wm.stop()
        await asyncio.sleep(1)

async def test_train(train: hardware.Train):
    print("Testing train")
    for s in (0,100,33,67,420):
        print("Setting speed @",s)
        train.set_speed(s)
        await asyncio.sleep(5)
        print("Stopping")
    train.stop()

async def test_train_long(train: hardware.Train):
    print("Full speed ahead!")
    train.set_speed(100)
    await asyncio.sleep(10)
    print("Full stop!")
    train.stop()

async def test_intersection(train: hardware.Train, i: hardware.Intersection):
    train.set_speed(100)
    for j in range(5):
        print(j, await i.entered())

async def test_crane(crane: hardware.Crane):
    for _ in range(5):
        print("Switching!")
        crane.switch_direction()
        await asyncio.sleep(1)
    print("All done!")
    crane.stop()

async def main():
    
    demo = await init_demo()

    async def watch_for_errors(do: list[asyncio.Task[None]]):
        for result in asyncio.as_completed(do):
            print("finished:",result)
            try:
                print(await result)
            except Exception as e:
                print(e)
                demo.stop()
                exit(1)

    async def stop():
        demo.stop()

    watcher = asyncio.Task(watch_for_errors([demo_thing._loop_handler_task for demo_thing in (demo.intersection_back,demo.traffic_light_back,demo.traffic_light_front,demo.crossing_guard_back,demo.crossing_guard_front,demo.windmill,demo.train,demo.cars,demo.crane) if demo_thing._loop_handler_task]))

    COMPONENTS = {
        "traffic lights 1": [test_traffic_lights, demo.traffic_light_back],
        "traffic lights 2": [test_traffic_lights, demo.traffic_light_front],
        "crossing guard 1": [test_crossing_guard, demo.crossing_guard_back],
        "crossing guard 2": [test_crossing_guard, demo.crossing_guard_front],
        "windmill 1": [test_windmill, demo.windmill],
        # "windmill 2": [test_windmill, wm2],
        "train": [test_train, demo.train],
        "train long": [test_train_long, demo.train],
        "intersection": [test_intersection, demo.intersection_back],
        "crane": [test_crane, demo.crane],
        "wait": [asyncio.sleep, 5],
        "long wait": [asyncio.sleep, 30],
        "quit": [stop],
    }

    if SINGLE_TEST_OVERRIDE != None:
        print(await COMPONENTS[SINGLE_TEST_OVERRIDE][0](*COMPONENTS[SINGLE_TEST_OVERRIDE][1:]))
        demo.stop()
        return
    
    last_component = None
    while last_component != "quit":
        if watcher.done():
            print(await watcher)
            demo.stop()
        print("Select a test to run:")
        for name in COMPONENTS:
            print(f" - {name}")
        
        component = input("> ").lower()
        if not component:
            component = last_component
        else:
            last_component = component

        if component in COMPONENTS:
            ret = await COMPONENTS[component][0](*COMPONENTS[component][1:])
            print(ret)
    demo.stop()

if __name__ == "__main__":
    asyncio.run(main())