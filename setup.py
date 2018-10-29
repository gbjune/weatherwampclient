import os
from setuptools import setup

# Utility function to read the README file.
# Used for the long_description.  It's nice, because now 1) we have a top level
# README file and 2) it's easier to type in the README file than to put a raw
# string in below ...

setup(
    name = "WAMP_weather_client",
    version = "0.0.1",
    author = "Geir Bjune",
    author_email = "geir@geirbjune.com",
    description = ("Weather WAMP client"),
    license = "BSD",
    keywords = "weather WAMP crossbar",
    url = "",
    packages=['weather_client'],
    long_description="",
    install_requires=['crossbar', 'uptime', 'Adafruit_GPIO', 'wiringpi'],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Topic :: Utilities",
        "License :: OSI Approved :: BSD License",
    ],
)
    
