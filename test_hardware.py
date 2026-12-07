import asyncio
import board, adafruit_motorkit
import inspect

import hardware

SINGLE_TEST_OVERRIDE = None
# SINGLE_TEST_OVERRIDE = "Crossing Guard 2"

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

async def main():
    mk = adafruit_motorkit.MotorKit()

    i = hardware.Intersection()
    tl1 = hardware.TrafficLight(board.D6, board.D26, board.D19, i)
    tl2 = hardware.TrafficLight(board.D16, board.D20, board.D21, i)
    cg1 = hardware.CrossingGuard(board.D12, 90, 100, i)
    cg2 = hardware.CrossingGuard(board.D13, 90, 180, i)
    wm1 = hardware.Windmill(mk.motor1)
    wm2 = hardware.Windmill(mk.motor2)
    train = hardware.Train(mk.motor3, [i])
    # crane = hardware.Crane(mk.motor4)

    async def stop():
        wm1.stop()
        wm2.stop()
        train.stop()
        exit(0)

    async def watch_for_errors(do: list[asyncio.Task]):
        for result in asyncio.as_completed(do):
            print(result)
            print(await result)
            await stop()

    watcher = asyncio.Task(watch_for_errors([i._loop_handler_task for i in (tl1,tl2,cg1,cg2,wm1) if i._loop_handler_task]))

    COMPONENTS = {
        "traffic lights 1": [test_traffic_lights, tl1],
        "traffic lights 2": [test_traffic_lights, tl2],
        "crossing guard 1": [test_crossing_guard, cg1],
        "crossing guard 2": [test_crossing_guard, cg2],
        "windmill 1": [test_windmill, wm1],
        "windmill 2": [test_windmill, wm2],
        "train": [test_train, train],
        "wait": [asyncio.sleep, 5],
        "quit": [stop],
    }

    if SINGLE_TEST_OVERRIDE != None:
        print(await COMPONENTS[SINGLE_TEST_OVERRIDE][0](*COMPONENTS[SINGLE_TEST_OVERRIDE][1:]))
        return

    last_component = None
    while True:
        if watcher.done():
            print(await watcher)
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