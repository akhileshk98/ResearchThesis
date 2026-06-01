import asyncio
import logging
from radar.sensor import RadarSensor

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)

CFG_FILE = "/home/akhilesh98/Public/ResearchThesis/ResearchThesis/config/IWRConfig.cfg"
CFG_PORT = "/dev/ttyUSB0"
DATA_PORT = "/dev/ttyUSB1"


async def print_data(sensor: RadarSensor):
    """
    Continuously prints DopplerPointCloud frames.
    """
    await asyncio.sleep(2)  # allow radar to warm up

    while True:
        pts = await sensor.read_frame()
        print(pts)


async def main():
    radar = RadarSensor(CFG_FILE, CFG_PORT, DATA_PORT)

    radar.load_config()
    radar.initialize()
    radar.connect()
    radar.send_config()

    # Create tasks
    task_start = asyncio.create_task(radar.start())
    task_print = asyncio.create_task(print_data(radar))

    # Run both forever
    await asyncio.gather(task_start, task_print)


if __name__ == "__main__":
    asyncio.run(main())
