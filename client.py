from autobahn.twisted.wamp import ApplicationRunner
from autobahn.twisted.wamp import ApplicationSession
from twisted.internet.defer import inlineCallbacks

import socket

from uptime import uptime
import platform


class MyComponent(ApplicationSession):

    has_hat = False;

    def uptime(self):
        return int(uptime())

    def deviceId(self):
        try:
            return self.get_mac_addr('eth0')
        except Exception as e:
            return self.get_mac_addr('eno1')

    def get_mac_addr(self, iface):
        with open("/sys/class/net/{}/address".format(iface), "r") as addrfile:
            mac = addrfile.readline().strip()
            return mac.translate(mac.maketrans("abcdef", "ABCDEF"))
        return ""


    def get_my_ip(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("test.geirbjune.com", 443))
            return s.getsockname()[0]

    def get_git_rev():
        return subprocess.check_output(
            ["git", "describe", "--dirty", "--always", "--tags"]).decode("utf-8").strip()

    def is_rpi(self):
        return platform.machine() == "armv7l"

    def is_rpi_with_display_hat(self):
        if (self.is_rpi()):
            try:
                with open("/proc/device-tree/hat/product", "r") as f:
                    name = f.readline()
                    print("Name = -{}-".format(name))
                    return name.find('Display-o-Tron HAT') != -1
            except Exception as e:
                print("exception detecting hat: {}".format(e))
        return False

    @inlineCallbacks
    def onJoin(self, details):
        self.has_hat = self.is_rpi_with_display_hat()
        print("session joined {} ".format(self.deviceId()))
        print("is pi: {}, has hat: {}".format(self.is_rpi(), self.has_hat))

        uptimefunc = "com.geirbjune.utils.{}.uptime".format(self.deviceId())
        ipfunc = "com.geirbjune.utils.{}.ip".format(self.deviceId())

        yield self.register(self.uptime, uptimefunc)
        yield self.register(self.get_my_ip, ipfunc)

        try:
            res = yield self.call(u'com.geirbjune.weather.register', self.deviceId())
            print("registered: {}".format(res))

        except Exception as e:
            print("register exception: {0}".format(e))

if (__name__ == "__main__"):
    runner = ApplicationRunner(url=u"ws://test.geirbjune.com:8080/ws",
                               realm=u"realm1")

    runner.run(MyComponent)
