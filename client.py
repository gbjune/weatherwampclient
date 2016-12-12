from autobahn.twisted.wamp import ApplicationRunner
from autobahn.twisted.wamp import ApplicationSession
from twisted.internet.defer import inlineCallbacks

import socket

from uptime import uptime

from utils import utils

if (utils.is_rpi_with_display_hat()):
    from dothat import lcd
    has_display = True
else:
    has_display = False

class Display:
    def __init__(self):
        global has_display
        if (has_display):
            lcd.clear()
            lcd.set_contrast(50)

    def display_line(self, line, string):
        if (not has_display):
            return

        if (len(string) > 16):
            print("Error with string length > 16")

        pos = int((16 - len(string)) / 2)
        if (line < 0):
            line = 0
        if (line > 2):
            line = 2

        lcd.set_cursor_position(pos, line)
        lcd.write(string)

class MyComponent(ApplicationSession):

    display = Display()

    def uptime(self):
        upt  = int(uptime())
        self.display.display_line(1, "Uptime: {}".format(upt))
        return int(uptime())

    def deviceId(self):
        try:
            return utils.get_mac_addr('eth0')
        except Exception as e:
            return utils.get_mac_addr('eno1')

    def get_my_ip(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("test.geirbjune.com", 443))
            self.display.display_line(0, "IP: {}".format(s.getsockname()[0]))
            return s.getsockname()[0]

    @inlineCallbacks
    def onJoin(self, details):
        self.display.display_line(2, "Connected");
        print("session joined {} ".format(self.deviceId()))

        uptimefunc = "com.geirbjune.utils.{}.uptime".format(self.deviceId())
        ipfunc = "com.geirbjune.utils.{}.ip".format(self.deviceId())

        yield self.register(self.uptime, uptimefunc)
        yield self.register(self.get_my_ip, ipfunc)

        try:
            res = yield self.call(u'com.geirbjune.weather.register', self.deviceId())
        except Exception as e:
            print("register exception: {0}".format(e))

if (__name__ == "__main__"):
    runner = ApplicationRunner(url=u"ws://test.geirbjune.com:8080/ws",
                               realm=u"realm1")

    runner.run(MyComponent)
