import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeHumitureSensor:
    """
    用于控制OpenBrother的温湿度传感器模块的类。

    Attributes:
        port (int): 温湿度传感器模块连接的端口号。
        ow (weonewire): 用于与传感器通信的weonewire对象。
        temperature (float): 存储当前读取到的温度值。
        humidity (float): 存储当前读取到的湿度值。
    """

    def __init__(self, port):
        """
        初始化温湿度传感器类。

        Args:
            port (int): 温湿度传感器模块连接的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        # 初始化温度值
        self.temperature = 0
        # 初始化湿度值
        self.humidity = 0

    def updateData(self):
        """
        更新温湿度传感器的数据。

        如果传感器复位失败，返回 0。
        成功时，从传感器读取湿度和温度数据，并更新类的属性。
        """
        # 重置传感器，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 发送更新数据的命令
        self.ow.writebyte(0x02)
        # 等待传感器响应
        self.ow.respond()
        # 读取湿度数据
        self.humidity = self.ow.readbyte()
        # 读取温度数据
        self.temperature = self.ow.readbyte()
        # Bug 修复：将 sleep_us 改为 time.sleep_us
        time.sleep_us(100)