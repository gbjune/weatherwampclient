#!/usr/bin/env python3

import collections
from pathlib import Path

Measurement = collections.namedtuple('Measurement',
                                     'deviceid temperature')


class DS18B20:
    def _scan_ds18b20(self):
        self.devicelist = []
        for file_path in Path('/sys/bus/w1/devices/').glob('*/w1_slave'):
            self.devicelist.append(file_path)

    def _deviceid_ds18b20(self):
        return "%s:03" % self.addr

    def __init__(self, addr):
        self.addr = addr

    def read_temperatures(self):
        self._scan_ds18b20()
        for filename in self.devicelist:
            with open(filename, "r") as file:
                enabled_string = file.readline().strip()
                temperature_string = file.readline().strip()
                if "YES" in enabled_string:
                    strings = temperature_string.split("=")
                    try:
                        temperature = float(strings[1]) / float(1000)
                        return Measurement(
                            self._deviceid_ds18b20(),
                            temperature)
                    except Exception:
                        pass

        return None


if (__name__ == "__main__"):
    ds18b20 = DS18B20("addr")
    result = ds18b20.read_temperatures()
    print("Sensor data: {} {}".format(result.deviceid, result.temperature))
