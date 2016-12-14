import platform
import socket
import subprocess
import os

def is_rpi():
    return platform.machine() == "armv7l"

def is_rpi_with_display_hat():
    if (is_rpi() and os.geteuid() == 0):
        try:
            with open("/proc/device-tree/hat/product", "r") as f:
                name = f.readline()
                return name.find('Display-o-Tron HAT') != -1
        except Exception as e:
            print("exception detecting hat: {}".format(e))
    return False


def get_mac_addr(iface):
    with open("/sys/class/net/{}/address".format(iface), "r") as addrfile:
        mac = addrfile.readline().strip()
        return mac.translate(mac.maketrans("abcdef", "ABCDEF"))
    return ""

def get_git_rev():
        return subprocess.check_output(
            ["git", "describe", "--dirty", "--always", "--tags"]).decode("utf-8").strip()

def get_my_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("test.geirbjune.com", 443))
        return s.getsockname()[0]
