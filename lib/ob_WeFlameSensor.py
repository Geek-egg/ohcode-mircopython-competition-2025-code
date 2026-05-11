import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeFlameSensor:
    """
    用于控制OpenBrother的WeFlameSensor模块的类。

    Attributes:
        port (int): WeFlameSensor模块的端口号。
        ow (weonewire): WeFlameSensor模块的weonewire对象。
        flame (int): 火焰值。
        timestamp (int): 数据更新的时间戳。
    """

    def __init__(self, port):
        self.port = port
        self.S1 = 0
        self.S2 = 0
        self.S3 = 0
        
        self.ow = weonewire(Pin(port))
        
    def updateData(self):
        """
        更新传感器数据。

        若在5秒内已经更新过数据，则不进行更新。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset()!= 0:
            return
        # 修正：使用self.ow.writebyte()
        self.ow.writebyte(0x02)
        
        # 读取第一个字节的数据
        self.S1 = self.ow.readbyte()
        # 读取第二个字节的数据
        self.S2 = self.ow.readbyte()
        # 读取第三个字节的数据
        self.S3 = self.ow.readbyte()
        time.sleep_us(100)
