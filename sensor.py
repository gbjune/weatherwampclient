import collections
from pathlib import Path
import utils
import os

from autobahn.wamp.types import CallResult


if utils.is_rpi():
    import wiringpi2

MCP9808 = collections.namedtuple('MCP9808', 'DeviceID fd')
Sensor = collections.namedtuple('Sensor', 'Type ID')

class Sensors():

    def __init__(self, ID):
        self.mcp9808_list = []
        self.ds18b20_list = []
        if utils.is_rpi():
            wiringpi2.wiringPiSetupSys()
            self.scan_mcp_9808()
            self.scan_ds18b20()
            self.ID = ID


    def scan_ds18b20(self):
        self.ds18b20_list = []
        for file_path in Path('/sys/bus/w1/devices/').glob('*/w1_slave'):
            self.ds18b20_list.append(file_path)

    def scan_mcp_9808(self):
        self.mcp9808_list = []
        for addr in range(0x18, 0x18 + 8):
            res = wiringpi2.wiringPiI2CSetup(addr)
            val = wiringpi2.wiringPiI2CReadReg16(res, 6)
            if val & 0xFF00 == 0x5400:
                wiringpi2.wiringPiI2CWriteReg16(res, 1, 0x0)
                self.mcp9808_list.append(MCP9808(DeviceID=addr, fd=res))
        else:
            os.close(res)


    def read_temperature_mcp9808_i2c(self, fd):
        if (utils.is_rpi()):
            temp = wiringpi2.wiringPiI2CReadReg16(fd, 5)
            #check MCP9808 register defs for the below
            sign = (temp & 0x0010) == 0x0010
            hi8bit = (temp & 0x000F) << 4
            lo8bit = (temp & 0xFF00) >> 8
            temperature = (lo8bit / float(16)) + float(hi8bit)
            if sign:
                temperature = 0 - (256 - temperature)

            return temperature

    def getSensors(self):
        sensors = []
        for mcp9808 in self.mcp9808_list:
            sensors.append({"Type" : "MCP9808", "ID" : mcp9808.fd})

        for ds18b20 in self.ds18b20_list:
            sensors.append({"Type" : "DS18B20", "ID" : ds18b20})

        return sensors

    def readSensor(self, sensortype, ID):
        if (sensortype == "MCP9808"):
            val = self.read_temperature_mcp9808_i2c(ID)
            sensorid = 0
            for mcp9808 in self.mcp9808_list:
                if (mcp9808.fd == ID):
                    sensorid = mcp9808.DeviceID
            return ({"Value": val,
                     "ID" : "{}:02:{:02d}".format(self.ID, sensorid - 0x18)})

        return None
