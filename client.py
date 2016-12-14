
import asyncio
from autobahn.asyncio.wamp import ApplicationRunner, ApplicationSession
from asyncio import coroutine

import time
import socket
from uptime import uptime
from utils import utils
import sys

if (utils.is_rpi_with_display_hat()):
    from dothat import lcd

class Display:
    has_display = False

    def __init__(self):
        self.has_display = utils.is_rpi_with_display_hat()
        if (self.has_display):
            lcd.clear()
            lcd.set_contrast(50)

    def display_line(self, line, string):
        if (not self.has_display):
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

    async def uptime(self):
        upt  = int(uptime())
        self.display.display_line(1, "Uptime: {}".format(upt))
        return int(uptime())

    def deviceId(self):
        try:
            return utils.get_mac_addr('eth0')
        except Exception as e:
            return utils.get_mac_addr('eno1')

    async def get_my_ip(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("test.geirbjune.com", 443))
            self.display.display_line(0, "IP: {}".format(s.getsockname()[0]))
            return s.getsockname()[0]

    def onLeave(self, details):
        self.display.display_line(2, "Left session")
        print("Leaving session")
        asyncio.get_event_loop().stop()
        
    def onDisconnect(self):
        self.display.display_line(2, "Disconnected")
        print("Disconnected")
        asyncio.get_event_loop().stop()
        
    @coroutine
    def onJoin(self, details):

        def uptime():
            print("Called uptime()")
            return self.uptime()

        def ip():
            print("Called ip()")
            return self.get_my_ip()
        
        self.display.display_line(2, "Connected")
        print("session joined {} ".format(self.deviceId()))

        uptimefunc = "com.geirbjune.utils.{}.uptime".format(self.deviceId())
        ipfunc = "com.geirbjune.utils.{}.ip".format(self.deviceId())

        yield from self.register(uptime, uptimefunc)
        yield from self.register(ip, ipfunc)

        try:
            yield from self.call(u'com.geirbjune.weather.register', self.deviceId())
        except Exception as e:
            print("register exception: {0}".format(e))

        yield from self.heartbeat()

    @coroutine
    def heartbeat(self):
        while True:
            try:
                print("Calling heartbeat")
                yield from self.call('com.geirbjune.weather.heartbeat',
                                     self.deviceId())
            except Exception as e:
                print("heartbeat exception: {}".format(e))

            yield from asyncio.sleep(25)
        

if (__name__ == "__main__"):
    asyncio.get_event_loop().set_debug(True)
    runner = ApplicationRunner("ws://test.geirbjune.com:8080/ws",
                               realm="realm1")
    runner.run(MyComponent)
    
