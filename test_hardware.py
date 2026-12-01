import asyncio
import board

import hardware

async def test_traffic_lights(tl: hardware.TrafficLight):
    print("Cycling...")
    for _ in range(3):
        for color in hardware.TrafficLightColor:
            print("Turning",color.value)
            tl.set(color)
            await asyncio.sleep(1)
    print("Finished Cycle")

async def main():
    i = hardware.Intersection()
    tl2 = hardware.TrafficLight(board.D16, board.D20, board.D21, i)
    await test_traffic_lights(tl2)

if __name__ == "__main__":
    asyncio.run(main())