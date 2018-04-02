#!/usr/bin/env python3

import wiringpi as wiringpi
import BMP180 as BMP180


class BMP180Wrapper:
    def __init__(self, id):
        self.bmp180 = BMP180.BMP180()
        self.id = id

        
    def deviceid_bmp180(self):
        return "%s:05"%(self.id)


    def read_data(self, elevation):
        try:
            if not self.bmp180.is_present():
                return (self.deviceid_bmp180(), None, None)

            temperature = self.bmp180.read_temperature()
            pressure = self.bmp180.read_sealevel_pressure(elevation) / 1000
            
            if (temperature < -40):
                print("BMP180 temperature out of range: {}".format(temperature))
                temperature = self.bmp180.read_temperature()

            if (temperature < -40):
                print("BMP180 temperature still out of range")
                temperature = None
                
            if (pressure < 80):
                print("BMP180 pressure out of range: {}".format(pressure))
                pressure = self.bmp180.read_sealevel_pressure(elevation) / 1000

            if (pressure < 80):
                print("BMP180 pressure still out of range: {}".format(pressure))
                pressure = None

            return (self.deviceid_bmp180(), temperature, pressure)

        except ValueError:
            print("BMP180 Value Error")
            return (self.deviceid_bmp180(), None, None)
        

    def is_present(self):
        return self.bmp180.is_present()
        
if (__name__ == '__main__'):
    wrapper = BMP180Wrapper("foo")
    wiringpi.wiringPiSetup()

    # scanning this list gives us file descriptors.
    # Either close those or just scan once.
    # Scanning once for now

    if (wrapper.is_present()):
        (id, temperature, pressure) = wrapper.read_data(0)

        print("id {} temperature: {} pressure {}".format(id, temperature, pressure))

    else:
        print("No BMP180 found")
