#!/usr/bin/env python3

import BMP280 as BMP280


class BMP280Wrapper:
    def __init__(self, id):
        self.bmp280 = BMP280.BMP280()
        self.id = id

        
    def deviceid_bmp280(self):
        return "%s:08"%(self.id)


    def read_data(self, elevation):
        try:
            if not self.bmp280.is_present():
                return (self.deviceid_bmp280(), None, None)

            temperature = self.bmp280.read_temperature()
            pressure = self.bmp280.read_sealevel_pressure(elevation) / 1000
            
            if (temperature < -40):
                print("BMP280 temperature out of range: {}".format(temperature))
                temperature = self.bmp280.read_temperature()

            if (temperature < -40):
                print("BMP280 temperature still out of range")
                temperature = None
                
            if (pressure < 80):
                print("BMP280 pressure out of range: {}".format(pressure))
                pressure = self.bmp280.read_sealevel_pressure(elevation) / 1000

            if (pressure < 80):
                print("BMP280 pressure still out of range: {}".format(pressure))
                pressure = None

            return (self.deviceid_bmp280(), temperature, pressure)

        except ValueError:
            print("BMP280 Value Error")
            return (self.deviceid_bmp280(), None, None)
        

    def is_present(self):
        return self.bmp280.is_present()
        
if (__name__ == '__main__'):
    wrapper = BMP280Wrapper("foo")

    # scanning this list gives us file descriptors.
    # Either close those or just scan once.
    # Scanning once for now

    if (wrapper.is_present()):
        (id, temperature, pressure) = wrapper.read_data(0)

        print("id {} temperature: {} pressure {}".format(id, temperature, pressure))

    else:
        print("No BMP280 found")
