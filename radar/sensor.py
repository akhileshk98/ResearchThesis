"""
sensor.py
---------
High‑level wrapper around pymmWave's IWR6843AOP class.

This module:
- Loads the radar .cfg file
- Connects to CFG + DATA UART ports
- Sends configuration to the radar
- Starts the radar asynchronously
- Streams DopplerPointCloud frames
"""

import asyncio
import logging
import numpy as np

from pymmWave.utils import load_cfg_file
from pymmWave.IWR6843AOP import IWR6843AOP


class RadarSensor:
    """
    Clean wrapper around pymmWave's IWR6843AOP class.
    """

    def __init__(self, cfg_path: str, cfg_port: str, data_port: str):
        self.cfg_path = cfg_path
        self.cfg_port = cfg_port
        self.data_port = data_port

        self.sensor = None
        self.cfg = None

        # Logger
        self.log = logging.getLogger("RadarSensor")
        self.log.setLevel(logging.DEBUG)

    # ---------------------------------------------------------
    # LOAD CONFIG
    # ---------------------------------------------------------
    def load_config(self):
        """Loads the mmWave .cfg file."""
        self.log.info(f"Loading config file: {self.cfg_path}")
        self.cfg = load_cfg_file(self.cfg_path)
        self.log.info("Config file loaded successfully.")

    # ---------------------------------------------------------
    # INITIALIZE SENSOR
    # ---------------------------------------------------------
    def initialize(self):
        """Creates the IWR6843AOP sensor instance."""
        self.log.info("Initializing IWR6843AOP sensor...")
        self.sensor = IWR6843AOP("1", verbose=False)
        self.log.info("Sensor instance created.")

    # ---------------------------------------------------------
    # CONNECT UART PORTS
    # ---------------------------------------------------------
    def connect(self):
        """Connects to CFG and DATA UART ports."""
        self.log.info(f"Connecting CFG port: {self.cfg_port}")
        if not self.sensor.connect_config(self.cfg_port, 115200):
            raise RuntimeError("Failed to connect CFG port")

        self.log.info(f"Connecting DATA port: {self.data_port}")
        if not self.sensor.connect_data(self.data_port, 921600):
            raise RuntimeError("Failed to connect DATA port")

        self.log.info("Both UART ports connected successfully.")

    # ---------------------------------------------------------
    # SEND CONFIG
    # ---------------------------------------------------------
    def send_config(self):
        """Sends the .cfg file to the radar."""
        self.log.info("Sending configuration to radar...")
        if not self.sensor.send_config(self.cfg, max_retries=1):
            raise RuntimeError("Failed to send radar configuration")
        self.log.info("Configuration sent successfully.")

    # ---------------------------------------------------------
    # START SENSOR
    # ---------------------------------------------------------
    async def start(self):
        """Starts the radar asynchronously."""
        self.log.info("Starting radar sensor...")
        await self.sensor.start_sensor()
        self.log.info("Radar started.")

    # ---------------------------------------------------------
    # READ FRAME
    # ---------------------------------------------------------
    async def read_frame(self) -> np.ndarray:
        """
        Reads one DopplerPointCloud frame.
        Returns:
            numpy array of shape (N, 4) → [x, y, z, doppler]
        """
        frame = await self.sensor.get_data()

        if frame is None or frame._data is None:
            self.log.warning("Received empty frame.")
            return np.empty((0, 4))

        pts = np.array(frame._data, dtype=float)
        self.log.debug(f"Received frame with {pts.shape[0]} points.")
        return pts

    # ---------------------------------------------------------
    # STOP SENSOR
    # ---------------------------------------------------------
    def stop(self):
        """Stops the radar and closes ports."""
        self.log.info("Stopping radar sensor...")
        try:
            self.sensor.stop_sensor()
            self.sensor.disconnect()
        except Exception as e:
            self.log.error(f"Error stopping radar: {e}")
        self.log.info("Radar stopped.")
