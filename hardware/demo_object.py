import _asyncio, asyncio

class DemoObject:
    _loop_handler_task: _asyncio.Task[None] | None

    def __init__(self):
        self._loop_handler_task = asyncio.Task(self._loop_handler())

    def __del__(self):
        if self._loop_handler_task:
            self._loop_handler_task.cancel()

    async def _loop_handler(self) -> None:
        '''
        Runs in the background and is responsible for managing the demo object.
        e.g. Switching crane direction, simulating wind speed changes, etc.
        '''
        ...