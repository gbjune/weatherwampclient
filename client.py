from autobahn.twisted.wamp import ApplicationRunner
from autobahn.twisted.wamp import ApplicationSession
from twisted.internet.defer import inlineCallbacks

class MyComponent(ApplicationSession):
    @inlineCallbacks
    def onJoin(self, details):
        print("session joined")
        try:
            res = yield self.call(u'com.geirbjune.utils.add2', 3, 4)
            print("add2 result: {}".format(res))
        except Exception as e:
            print("add2 error: {0}".format(e))


runner = ApplicationRunner(url=u"ws://test.geirbjune.com:8080/ws",
                           realm=u"realm1")
runner.run(MyComponent)
