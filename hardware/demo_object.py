import _asyncio, asyncio

class DemoObject:
    _loop_handler_task: _asyncio.Task[None] | None

    def __init__(self):

        async def _loop_handler_wrapper():
            while True:
                try:
                    await self._loop_handler()
                    break
                except Exception as e:
                    print(e)
                    await asyncio.sleep(1)

        self._loop_handler_task = asyncio.Task(_loop_handler_wrapper(), loop=asyncio.get_running_loop())

    def __del__(self):
        if self._loop_handler_task:
            self._loop_handler_task.cancel()

    async def _loop_handler(self) -> None:
        '''
        Runs in the background and is responsible for managing the demo object.
        e.g. Switching crane direction, simulating wind speed changes, etc.
        '''
        ...