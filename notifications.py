import datetime, aiohttp, asyncio

LOG_FILE = "./log.txt"

def log(mesg: str) -> None:
    try:
        with open(LOG_FILE, "at") as f:
            time = datetime.datetime.now()
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " -- " + mesg + "\n")
    except OSError as error:
        print(LOG_FILE, "read failed: ", error)


# PUT request to discord webhook
async def notify(mesg: str) -> None:
    async with aiohttp.ClientSession() as client:
        await client.put(url="", data="", headers="")


async def log_and_notify(mesg: str) -> None:
    log(mesg)
    await notify(mesg)

