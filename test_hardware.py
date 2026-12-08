import asyncio
import board, adafruit_motorkit
import busio
import digitalio

from datetime import datetime

import hardware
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

async def flip_pin(p: Pin):
    p2 = digitalio.DigitalInOut(p)
    p2.direction = digitalio.Direction.OUTPUT
    p2.value = True
    await asyncio.sleep(1)
    p2.value = False

async def main():
    mk = adafruit_motorkit.MotorKit()

    await flip_pin(board.D25)
    await asyncio.sleep(1)

    while True:
        try:
            i2c1 = busio.I2C(board.SCL, board.SDA)
            i2c2 = busio.I2C(board.D1, board.D0)
            i1 = hardware.Intersection(i2c2,i2c1)
            i2 = hardware.ReverseIntersection(i1)
            break
        except Exception as e:
            print(datetime.now(), e)
            await asyncio.sleep(1)

    tl1 = hardware.TrafficLight(board.D6, board.D26, board.D19, i1)
    tl2 = hardware.TrafficLight(board.D16, board.D20, board.D21, i2)
    cg1 = hardware.CrossingGuard(board.D23, 90, 100, i1)
    cg2 = hardware.CrossingGuard(board.D13, 90, 180, i2)
    wm1 = hardware.Windmill(mk.motor1)
    # wm2 = hardware.Windmill(mk.motor2)
    train = hardware.Train(mk.motor3)
    crane = hardware.Crane(mk.motor2, board.D27, 50)
    cars = hardware.Cars(board.D18, 155, {31: i1, 60: i2})

    async def stop():
        wm1.stop()
        # wm2.stop()
        train.stop()
        crane.stop()
        exit(0)

    async def watch_for_errors(do: list[asyncio.Task[None]]):
        for result in asyncio.as_completed(do):
            print("finished:",result)
            try:
                print(await result)
            except Exception as e:
                print(e)
                await stop()

    watcher = asyncio.Task(watch_for_errors([demo_thing._loop_handler_task for demo_thing in (i1,tl1,tl2,cg1,cg2,wm1,train,cars,crane) if demo_thing._loop_handler_task]))

    COMPONENTS = {
        "traffic lights 1": [test_traffic_lights, tl1],
        "traffic lights 2": [test_traffic_lights, tl2],
        "crossing guard 1": [test_crossing_guard, cg1],
        "crossing guard 2": [test_crossing_guard, cg2],
        "windmill 1": [test_windmill, wm1],
        # "windmill 2": [test_windmill, wm2],
        "train": [test_train, train],
        "train long": [test_train_long, train],
        "intersection": [test_intersection, i1],
        "crane": [test_crane, crane],
        "wait": [asyncio.sleep, 5],
        "long wait": [asyncio.sleep, 30],
        "quit": [stop],
    }

    if SINGLE_TEST_OVERRIDE != None:
        print(await COMPONENTS[SINGLE_TEST_OVERRIDE][0](*COMPONENTS[SINGLE_TEST_OVERRIDE][1:]))
        await stop()
        return
    
    last_component = None
    while True:
        if watcher.done():
            print(await watcher)
            await stop()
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

if __name__ == "__main__":
    asyncio.run(main())