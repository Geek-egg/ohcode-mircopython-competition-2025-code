import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeUVSensor:
    """
    用于控制OpenBrother的WeUVSensor模块的类。

    Attributes:
        port (int): WeUVSensor模块的端口号。
        ow (weonewire): WeUVSensor模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化紫外线传感器类。

        Args:
            port (int): WeUVSensor模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取紫外线传感器的原始值。

        Returns:
            int: 紫外线传感器的原始值，如果重置失败则返回0。
        """
        value = 0
        # 重置传感器，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 发送获取值的命令
        self.ow.writebyte(0x02)
        # 获取响应
        self.ow.respond()
        # 读取传感器返回的值
        value = self.ow.readbyte()
        # 延时10微秒
        time.sleep_us(10)
        return value

    def getIndex(self):
        """
        获取紫外线指数。

        Returns:
            int: 紫外线指数，如果重置失败则返回0。
        """
        value = 0
        # 重置传感器，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 发送获取指数的命令
        self.ow.writebyte(0x03)
        # 获取响应
        self.ow.respond()
        # 读取传感器返回的指数值
        value = self.ow.readbyte()
        # 延时10微秒
        time.sleep_us(10)
        return value