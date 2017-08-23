#!/usr/bin/env python3

import wiringpi as wiringpi
from uptime import uptime
import traceback

import collections
import sys
import os

MCP9808Sensor = collections.namedtuple('MCP9808', 'DeviceID fd')
Measurement = collections.namedtuple('Measurement',
                                     'deviceid temperature')

#globals

class MCP9808:

    def deactivate_mcp9808(self, device):
        wiringpi.wiringPiI2CWriteReg16(device, 1, 0x100)


    def activate_mcp9808(self, device):
        wiringpi.wiringPiI2CWriteReg16(device, 1, 0x0)


    def scan_mcp_9808(self):
        self.mylist = []
        for addr in range(0x18, 0x18 + 8):
            res = wiringpi.wiringPiI2CSetup(addr)
            val = wiringpi.wiringPiI2CReadReg16(res, 6)
            if val & 0xFF00 == 0x5400:
                self.activate_mcp9808(res)
                self.mylist.append(MCP9808Sensor(DeviceID=addr, fd=res))
            else:
                os.close(res)
    
    def dump_i2c_regs(self, mcp9808):
        for reg in range(1, 6):
            print("Value : {}".format(
                wiringpi.wiringPiI2CReadReg16(mcp9808.fd, reg)))

    def deviceid(self, machineid, deviceaddr):
        return "{}:02:{:02d}".format(machineid, deviceaddr - 0x18)

    def read_temperatures(self, machineid):
        resultlist = []
        for mcp9808 in self.mylist:
            self.activate_mcp9808(mcp9808.fd)
            temp = wiringpi.wiringPiI2CReadReg16(mcp9808.fd, 5)
        
            sign = (temp & 0x0010) == 0x0010
            hi8bit = (temp & 0x000F) << 4
            lo8bit = (temp & 0xFF00) >> 8
            temperature = (lo8bit / float(16)) + float(hi8bit)
            if sign:
                temperature = 0 - (256 - temperature)
            resultlist.append(Measurement(
                deviceid=self.deviceid(machineid, mcp9808.DeviceID),
                temperature=temperature))
            self.deactivate_mcp9808(mcp9808.fd)
        return resultlist

            
    def __init__(self):
        self.scan_mcp_9808()

if (__name__ == "__main__"):
    wiringpi.wiringPiSetup()
    mcp = MCP9808()
    for sensor in mcp.mylist:
        print("Sensor {} {}".format(sensor.DeviceID, sensor.fd))

    mcp.read_temperatures()
    for result in mcp.resultlist:
        print("Sensor data: {} {}".format(result.deviceid, result.temperature))

