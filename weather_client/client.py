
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

class MyComponent(ApplicationSession):

    def deviceId(self):
        try:
            return utils.get_mac_addr('eth0')
        except Exception as e:
            return utils.get_mac_addr('eno1')

    def onLeave(self, details):
        print("Leaving session {} ", details)

    def onDisconnect(self):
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
            return upt

        def ip():
            retval = utils.get_my_ip()
            return retval

        def revfunc():
            return self.rev;

        print("session joined {} ".format(self.deviceId()))

        done = False
        registered = False
        while True:
            try:
                starttime = uptime()
                if (not registered):
                    yield self.call(u'com.geirbjune.weather.register', self.deviceId())
                    registered = True

                yield self.call(u'com.geirbjune.weather.heartbeat', self.deviceId())
                print("Sent heartbeat")

            except Exception as e:
                print("exception: {}".format(e))
                    
            time_taken = uptime() - starttime
            time.sleep(30 - time_taken)
                
                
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

    runner = ApplicationRunner(url=u'ws://test.geirbjune.com:8080/ws', realm=u'realm1')
    runner.run(MyComponent)
    print("Exited runner")
