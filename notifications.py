import datetime, aiohttp, os

LOG_FILE = "./log.txt"
# This is a temporary webhook, the final one won't be in git :)
WEBHOOK_URL=os.environ["DISCORD_WEBHOOK_URL"]

def log(mesg: str) -> None:
    try:
        with open(LOG_FILE, "at") as f:
            time = datetime.datetime.now()
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " -- " + mesg + "\n")
    except OSError as error:
        print(LOG_FILE, "read failed: ", error)


# PUT request to discord webhook
async def notify(mesg: str) -> None:
    time = datetime.datetime.now()
    async with aiohttp.ClientSession() as client:
        await client.post(url=WEBHOOK_URL, json={"content":f'{time.strftime("%Y-%m-%d %H:%M:%S")} -- {mesg}'}, headers={"Content-Type": "application/json"})


async def log_and_notify(mesg: str) -> None:
    log(mesg)
    await notify(mesg)

