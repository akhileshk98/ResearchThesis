from pymmWave.utils import load_cfg_file
from pymmWave.sensor import Sensor
from pymmWave.IWR6843AOP import IWR6843AOP
from asyncio import get_event_loop, sleep


sensor1 = IWR6843AOP("1", verbose=False)
file = load_cfg_file("/home/akhilesh98/Public/ResearchThesis/ResearchThesis/config/IWRConfig.cfg")

# Your CONFIG serial port name
config_connected = sensor1.connect_config('/dev/ttyUSB0', 115200)
if not config_connected:
    print("Config connection failed.")
    exit()

# Your DATA serial port name
data_connected = sensor1.connect_data('/dev/ttyUSB1', 921600)
if not data_connected:
    print("Data connection failed.")
    exit()

if not sensor1.send_config(file, max_retries=1):
    print("Sending configuration failed")
    exit()

# Sets up doppler filtering to remove static noise
sensor1.configure_filtering(.05)

# Basic coroutine to print data from the sensor
async def print_data(sens: Sensor):
    await sleep(2)
    while True:
        print(await sens.get_data())  # get_data() -> DopplerPointCloud.


if __name__ == "__main__":
    event_loop = get_event_loop()
    event_loop.create_task(sensor1.start_sensor())
    event_loop.create_task(print_data(sensor1))
    event_loop.run_forever()