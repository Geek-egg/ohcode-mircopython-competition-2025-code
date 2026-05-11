import socket
import network
from network import WLAN
wlan_ap = None
def set_AP(ssid,key):
    global wlan_ap
    wlan_ap = WLAN(network.AP_IF)
    wlan_ap.config(ssid=ssid, key=key)
    wlan_ap.config(security=network.AUTH_WPA2_PSK)
    wlan_ap.active()
def get_AP_ip():
    global wlan_ap
    if wlan_ap:
        return wlan_ap.ifconfig()[0]
    else:
        return '0.0.0.0'


class udp_communication:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.data = 0
        self.addr = None
        self.ipp = False
        self.port = False
    def listen(self,ip,port):
        self.sock.bind((ip,int(port)))
        self.set_recv_timeout(0.2)
    def set_recv_timeout(self,value = 1):
        self.sock.settimeout(value)
    def recv_msg(self,num,*state):
        try:
            self.data, self.addr = self.sock.recvfrom(int(num))
        except OSError:
            self.data = b'None'
        if state:
            return self.data.decode('utf-8')
        else:
            return self.data
    def send_msg(self,data,ip,port):
        data = str(data)
        self.sock.sendto(data.encode('utf-8'), (ip,int(port)))
    def message_addr(self,pd):
        if pd == 0:
            self.ipp = True
        if pd == 1:
            self.port = True
        if self.addr :
            dd = self.addr[pd]
            if self.ipp and self.port :
                self.addr = None
                self.ipp = False
                self.port = False
            return dd
        return ('0.0.0.0',1111)[pd]
    def close(self):
        self.sock.close()



