from autobahn.twisted.wamp import ApplicationRunner
from autobahn.twisted.wamp import ApplicationSession
from twisted.internet.defer import inlineCallbacks

import socket

from uptime import uptime

class MyComponent(ApplicationSession):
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


    @inlineCallbacks
    def onJoin(self, details):
        print("session joined {} ".format(self.deviceId()))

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
