"""WeTiltSwitchSensor micropython 驱动"""
import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeTiltSwitchSensor:
    """
    倾斜开关传感器驱动类

    该类用于与倾斜开关传感器进行通信，获取传感器的状态值。
    """

    def __init__(self, port):
        """
        初始化，设置通信端口

        Args:
            port (int): 传感器连接的端口号
        """
        # 存储传感器连接的端口号
        self.port = port
        # 使用指定端口初始化单总线对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取倾斜开关状态函数

        Returns:
            int: 传感器的状态值，如果重置总线失败则返回 0
        """
        # 初始化返回值为 0
        value = 0

        # 原代码中reset、writebyte等函数调用有误，应使用self.ow调用
        # 重置总线，如果失败则返回 0
        if self.ow.reset() != 0:
            return 0
        # 写入命令 0x02，请求读取传感器状态
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 读取设备返回的状态值
        value = self.ow.readbyte()
        # 延时 500 微秒
        time.sleep_us(500)
        # 返回读取到的状态值
        return value