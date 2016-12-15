
import asyncio
from autobahn.twisted.wamp import ApplicationRunner, ApplicationSession
from twisted.internet.defer import inlineCallbacks
from twisted.internet.protocol import ReconnectingClientFactory
from autobahn.twisted import wamp, websocket
from twisted.python import log
from twisted.internet import reactor
from autobahn.wamp import types, auth

import time
from uptime import uptime
import sys
import os
import configparser
import traceback

import utils

if utils.is_rpi():
    import wiringpi

from sensor import Sensors
from display import Display


user=""
secret=""

class MyComponent(ApplicationSession):

    def deviceId(self):
        try:
            return utils.get_mac_addr('eth0')
        except Exception as e:
            return utils.get_mac_addr('eno1')

    def onLeave(self, details):
        self.display.display_line(2, "Left session")
        print("Leaving session {} ", details)

    def onDisconnect(self):
        self.display.display_line(2, "Disconnected")
        print("Disconnected")

    def onChallenge(self, challenge):
        self.log.info("Challenge accepted")
        if challenge.method == u"wampcra":
            global secret
            signature = auth.compute_wcs(secret.encode("utf8"),
                                         challenge.extra['challenge'].encode("utf8"))
            return signature.decode('ascii')

    def onConnect(self):
        self.log.info("onConnect")
        global user
        self.join(u"realm1", [u"wampcra"], user)

    def __init__(self, config):
        super(MyComponent, self).__init__(config)
        self.display = Display()
        self.sensors = Sensors(self.deviceId())
        self.rev = utils.get_git_rev()


    @inlineCallbacks
    def onJoin(self, details):

        self.isConnected = True

        def getsensors():
            sensors = self.sensors.getSensors()
            return sensors

        def getsensorvalue(sensortype, id):
            return self.sensors.readSensor(sensortype, id)

        def uptimefunc():
            upt = int(uptime())
            self.display.display_line(1, "Uptime: {}".format(upt))
            return upt

        def ip():
            retval = utils.get_my_ip()
            self.display.display_line(0, "IP: {}".format(retval))
            return retval

        def revfunc():
            return self.rev;

        self.display.display_line(2, "Connected")
        print("session joined {} ".format(self.deviceId()))

        getsensorsfuncname = "com.geirbjune.weather.{}.sensors".format(self.deviceId())
        getsensorvaluefuncname = "com.geirbjune.weather.{}.getsensor".format(self.deviceId())

        prefix = "com.geirbjune.utils.{}".format(self.deviceId())
        uptimefuncname = "{}.uptime".format(prefix)
        ipfuncname = "{}.ip".format(prefix)
        revfuncname = "{}.revision".format(prefix)

        yield self.register(uptimefunc, uptimefuncname)
        yield self.register(ip, ipfuncname)
        yield self.register(revfunc, revfuncname)
        yield self.register(getsensors, getsensorsfuncname)
        yield self.register(getsensorvalue, getsensorvaluefuncname)

        retry = 5
        done = False
        while (retry > 0 and not done):
            try:
                self.call(u'com.geirbjune.weather.register', self.deviceId())
                done = True

            except Exception as e:
                retry -= 1
                time.sleep(5)
                print("register exception: {}".format(e))

        if (not done):
            print("Error registering")
                    
                
class MyClientFactory(websocket.WampWebSocketClientFactory, ReconnectingClientFactory):
    maxDelay = 30

    def clientConnectionFailed(self, connector, reason):
        print("Client connection failed .. retrying ..")
        self.retry(connector)

    def clientConnectionLost(self, connector, reason):
        print("Client connection lost .. retrying ..")
        self.retry(connector)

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

    log.startLogging(sys.stdout)
    component_config = types.ComponentConfig(realm = "realm1")
    session_factory = wamp.ApplicationSessionFactory(config = component_config)
    session_factory.session = MyComponent

    transport_factory = MyClientFactory(session_factory)

    transport_factory.host = 'test.geirbjune.com'
    transport_factory.port = 8080
    transport_factory.resource = '/ws'
    websocket.connectWS(transport_factory)

    reactor.run()
    print("Exited runner")
