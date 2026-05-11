import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeMultipleGrayscaleSensor:
    """
    用于控制OpenBrother的WeMultipleGrayscaleSensor模块的类。

    Attributes:
        port (int): WeMultipleGrayscaleSensor模块的端口号。
        ow (weonewire): WeMultipleGrayscaleSensor模块的weonewire对象。
        S1 (int): 传感器1的数据值
        S2 (int): 传感器2的数据值
        S3 (int): 传感器3的数据值
        S4 (int): 传感器4的数据值
    """

    def __init__(self, port):
        """
        初始化WeMultipleGrayscaleSensor类的实例。

        Args:
            port (int): 传感器模块连接的端口号
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        self.S1 = 0
        self.S2 = 0
        self.S3 = 0
        self.S4 = 0

    def startRead(self, data_type=0):
        """
        开始从传感器读取数据。

        Args:
            data_type (int, optional): 读取数据的类型，默认为0。

        Returns:
            None
        """
        # 原代码中reset等方法调用有误，应使用self.ow对象调用
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x02 + data_type)
        self.ow.respond()
        self.S1 = self.ow.readbyte()
        self.S2 = self.ow.readbyte()
        self.S3 = self.ow.readbyte()
        self.S4 = self.ow.readbyte()

    def setAccurary(self, value):
        """
        设置传感器的精度。

        Args:
            value (int): 要设置的精度值

        Returns:
            None
        """
        # 原代码中reset等方法调用有误，应使用self.ow对象调用
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x04)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(value)
        time.sleep_ms(40)

    def setRGB(self, value):
        """
        设置传感器的RGB相关参数。

        Args:
            value (int): 要设置的RGB参数值

        Returns:
            None
        """
        # 原代码中reset等方法调用有误，应使用self.ow对象调用
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x05)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(value)
        time.sleep_ms(40)

    def startLearn(self):
        """
        启动传感器的学习模式。

        Returns:
            None
        """
        # 原代码中reset等方法调用有误，应使用self.ow对象调用
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x06)
        time.sleep_ms(40)
        