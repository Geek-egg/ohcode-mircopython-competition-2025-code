import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeMultipleLineFollower:
    """
    用于控制OpenBrother的WeMultipleLineFollower模块的类。

    Attributes:
        port (int): WeMultipleLineFollower模块的端口号。
        ow (weonewire): WeMultipleLineFollower模块的weonewire对象。
        S1 - S5 (int): 五个传感器的值。
    """

    def __init__(self, port):
        """
        初始化类实例。

        Args:
            port (int): WeMultipleLineFollower模块的端口号。
        """
        self.port = port
        # 初始化五个传感器的值
        self.S1 = 0
        self.S2 = 0
        self.S3 = 0
        self.S4 = 0
        self.S5 = 0
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def updateData(self, data_type=0):
        """
        更新传感器数据。

        Args:
            data_type (int): 数据类型，0或其他值，不同值获取数据方式不同。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset() != 0:
            return
        if data_type:
            # 修正：使用self.ow.writebyte()
            self.ow.writebyte(0x02)
            # 修正：使用self.ow.respond()
            self.ow.respond()
            # 修正：使用self.ow.readbyte()
            self.S1 = self.ow.readbyte()
            self.S2 = self.ow.readbyte()
            self.S3 = self.ow.readbyte()
            self.S4 = self.ow.readbyte()
            self.S5 = self.ow.readbyte()
        else:
            # 修正：使用self.ow.writebyte()
            self.ow.writebyte(0x03)
            # 修正：使用self.ow.respond()
            self.ow.respond()
            # 修正：使用self.ow.readbyte()
            data_in = self.ow.readbyte()
            self.S1 = data_in & 0x01
            self.S2 = (data_in & 0x02) >> 1
            self.S3 = (data_in & 0x04) >> 2
            self.S4 = (data_in & 0x08) >> 3
            self.S5 = (data_in & 0x10) >> 4

    def setLED(self, isOn=0):
        """
        设置LED灯的开关状态。

        Args:
            isOn (int): 1表示打开，0表示关闭。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset() != 0:
            return
        if isOn:
            # 修正：使用self.ow.writebyte()
            self.ow.writebyte(0x04)
        else:
            # 修正：使用self.ow.writebyte()
            self.ow.writebyte(0x05)