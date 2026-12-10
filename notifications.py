import datetime, aiohttp, asyncio

LOG_FILE = "./log.txt"
# This is a temporary webhook, the final one won't be in git :)
WEBHOOK_URL="https://discord.com/api/webhooks/1580643293467906202/fvz-FiN2RPq84LfkHc21DWKkCeK-3_3glgUeUufJkSiSMuweLLDkyLrRXkyF0xMlOFdN"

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
        await client.put(url=WEBHOOK_URL, json={"content":mesg}, headers={"Content-Type": "application/json"})


async def log_and_notify(mesg: str) -> None:
    log(mesg)
    await notify(mesg)

