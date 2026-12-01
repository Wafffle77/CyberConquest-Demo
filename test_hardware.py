import asyncio
import board
import inspect

import hardware

SINGLE_TEST_OVERRIDE = "Crossing Guard 2"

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



async def main():
    i = hardware.Intersection()
    tl1 = hardware.TrafficLight(board.D6, board.D26, board.D19, i)
    tl2 = hardware.TrafficLight(board.D16, board.D20, board.D21, i)
    cg1 = hardware.CrossingGuard(board.D12, 90, 100)
    cg2 = hardware.CrossingGuard(board.D13, 90, 180)

    COMPONENTS = {
        "Traffic Lights 1": [test_traffic_lights, tl1],
        "Traffic Lights 2": [test_traffic_lights, tl2],
        "Crossing Guard 1": [test_crossing_guard, cg1],
        "Crossing Guard 2": [test_crossing_guard, cg2],
        "Quit": [exit, 0]
    }

    if SINGLE_TEST_OVERRIDE != None:
        print(await COMPONENTS[SINGLE_TEST_OVERRIDE][0](*COMPONENTS[SINGLE_TEST_OVERRIDE][1:]))
        return

    last_component = None
    while True:
        print("Select a test to run:")
        for name in COMPONENTS:
            print(f" - {name}")
        
        component = input("> ")
        if not component:
            component = last_component
        else:
            last_component = component

        if component in COMPONENTS:
            ret = await COMPONENTS[component][0](*COMPONENTS[component][1:])
            print(ret)

if __name__ == "__main__":
    asyncio.run(main())