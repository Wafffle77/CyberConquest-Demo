import asyncio

async def crossing_guard_loop(DemoObject demo) -> None:
    while True:
        await userInput # TODO nonsense


async def train_loop(DemoObject demo) -> None:
    train = Train(demo)
    crossingGuard0 = CrossingGuard(demo)

    while True:
        await asyncio.sleep(2) # fake traveling

        prevSpeed = train.get_speed()
        train.speed(0)
        await crossingGuard0.get() == UP
        train.speed(prevSpeed)

async def main() -> None:
    demo = DemoObject()

    await asyncio.gather(
        train_loop(demo),
        crossing_guard_loop(demo),
        ...
    )



asyncio.run(main())
