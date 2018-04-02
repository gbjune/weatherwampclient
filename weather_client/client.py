from autobahn.twisted.wamp import ApplicationRunner, ApplicationSession
from twisted.internet.defer import inlineCallbacks
from autobahn.wamp import auth
from twisted.internet._sslverify import OpenSSLCertificateAuthorities
from twisted.internet.ssl import CertificateOptions

import time
from uptime import uptime
import os
import six
from OpenSSL import crypto
import configparser

import MCP9808 as MCP9808
import BMP180Wrapper as BMP180Wrapper
import BMP280Wrapper as BMP280Wrapper
import utils
import DS18B20 as DS18B20

if utils.is_rpi():
    import wiringpi


class MyComponent(ApplicationSession):

    def deviceId(self):
        try:
            return utils.get_mac_addr('eth0')
        except Exception as e:
            try:
                return utils.get_mac_addr('wlan0')
            except Exception as e2:
                return utils.get_mac_addr('eno1')

    def onLeave(self, details):
        print("Leaving session {} ", details)

    def onDisconnect(self):
        print("Disconnected")

    def onChallenge(self, challenge):
        self.log.info("Challenge accepted")
        if challenge.method == u"wampcra":
            global secret
            signature = auth.compute_wcs(
                secret.encode("utf8"),
                challenge.extra['challenge'].encode("utf8"))
            return signature.decode('ascii')

    def onConnect(self):
        self.log.info("onConnect")
        global user
        self.join(u"realm1", [u"wampcra"], user)

    def __init__(self, config):
        super(MyComponent, self).__init__(config)
        self.rev = utils.get_git_rev()

    @inlineCallbacks
    def onJoin(self, details):
        mcp9808 = MCP9808.MCP9808(self.deviceId())
        bmp180 = BMP180Wrapper.BMP180Wrapper(self.deviceId())
        bmp280 = BMP280Wrapper.BMP280Wrapper(self.deviceId())
        ds18b20 = DS18B20.DS18B20(self.deviceId())
        self.isConnected = True

        print("session joined {} ".format(self.deviceId()))

        registered = False
        while True:
            try:
                starttime = uptime()
                if (not registered):
                    yield self.call(u'com.geirbjune.weather.register',
                                    self.deviceId())
                    registered = True

                yield self.call(u'com.geirbjune.weather.heartbeat',
                                self.deviceId())
                print("Sent heartbeat")

                yield self.call(u'com.geirbjune.weather.logUptime',
                                self.deviceId(),
                                int(uptime()),
                                self.rev,
                                utils.get_my_ip())

                mcp9808temps = mcp9808.read_temperatures()
                for temp in mcp9808temps:
                    print("Temperature: {} sensors {}".format(
                        temp.temperature, temp.deviceid))
                    yield self.call(u'com.geirbjune.weather.logTemperature',
                                    temp.deviceid, temp.temperature, 0)

                (deviceid, temperature, pressure) = bmp180.read_data(190)
                if (temperature is not None):
                    print("Temperature: {} sensors {}".format(
                        temperature, deviceid))
                    yield self.call(u'com.geirbjune.weather.logTemperature',
                                    deviceid, temperature, 0)

                if (pressure is not None):
                    print("Pressure: {}".format(pressure))
                    yield self.call(u'com.geirbjune.weather.logPressure',
                                    self.deviceId(), pressure, 0)

                (deviceid, temperature, pressure) = bmp280.read_data(190)
                if (temperature is not None):
                    print("Temperature: {} sensors {}".format(
                        temperature, deviceid))
                    yield self.call(u'com.geirbjune.weather.logTemperature',
                                    deviceid, temperature, 0)

                if (pressure is not None):
                    print("Pressure: {}".format(pressure))
                    yield self.call(u'com.geirbjune.weather.logPressure',
                                    self.deviceId(), pressure, 0)

                result = ds18b20.read_temperatures()
                if (result is not None):
                    print("Temperature: {}".format(result.temperature))
                    yield self.call(u'com.geirbjune.weather.logTemperature',
                                    result.deviceid, result.temperature, 0)

            except Exception as e:
                print("exception: {}".format(e))
                registered = False

            time_until_next = 60 - (uptime() - starttime)
            time.sleep(time_until_next)


if (__name__ == "__main__"):
    if utils.is_rpi():
        wiringpi.wiringPiSetupSys()

    parser = configparser.ConfigParser()
    try:
        parser.read(os.getcwd() + "/config.ini")
    except Exception as e:
        print("Error reading config file {}", type(e))
#        traceback.print_exc()

    global user
    user = parser.get("auth", "user", fallback="anon")
    global secret
    secret = parser.get("auth", "secret", fallback="none")

    cacert = crypto.load_certificate(
        crypto.FILETYPE_PEM,
        six.u(open(os.getcwd() + "/server_cert.pem", 'r').read()))

    options = CertificateOptions(
        trustRoot=OpenSSLCertificateAuthorities([cacert]),
        )

    runner = ApplicationRunner(url=u'wss://test.geirbjune.com:8080/ws',
                               realm=u'realm1',
                               ssl=options)
    runner.run(MyComponent, True, True)
    print("Exited runner")
