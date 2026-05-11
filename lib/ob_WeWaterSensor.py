"""WeTiltSwitchSensor micropython 驱动"""
import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class WeWaterSensor:
    """
    WeWaterSensor类用于驱动水传感器，通过单总线协议与传感器通信获取数据。

    Attributes:
        port (int): 传感器连接的端口号。
        ow (weonewire): 单总线对象，用于与传感器进行通信。
    """
    def __init__(self, port):
        """
        初始化WeWaterSensor类的实例。

        Args:
            port (int): 传感器连接的端口号。
        """
        self.port = port
        # 使用指定端口初始化单总线对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        从水传感器读取数据。

        Returns:
            int: 传感器返回的值，如果单总线复位失败则返回0。
        """
        value = 0
        # 尝试复位单总线，如果复位失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 向传感器写入命令0x02
        self.ow.writebyte(0x02)
        # 等待传感器响应
        self.ow.respond()
        # 从传感器读取一个字节的数据
        value = self.ow.readbyte()
        # 延时10微秒
        time.sleep_us(10)
        return value