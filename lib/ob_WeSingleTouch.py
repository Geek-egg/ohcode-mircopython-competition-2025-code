"""Single Touch Sensor python drive"""
# 导入 openbrother 库
import openbrother
# 关闭 openbrother 库的调试信息输出
openbrother.osdebug(0)
from openbrother import weonewire
# 从 machine 模块导入 Pin 类
from machine import Pin
# 导入 time 模块用于时间相关操作
import time

class WeSingleTouch:
    """
    单触摸传感器的 Python 驱动类。

    Attributes:
        port (int): 传感器连接的端口号。
        ow (weonewire): 单总线对象，用于与传感器通信。
    """
    def __init__(self, port):
        """
        初始化单触摸传感器类。

        Args:
            port (int): 传感器连接的端口号。
        """
        self.port = port
        # 初始化单总线对象，使用传入的端口号初始化 Pin 对象
        self.ow = weonewire(Pin(port))

    def setMode(self, mode):
        """
        设置传感器的工作模式。

        Args:
            mode (int): 要设置的模式。

        Returns:
            None: 如果单总线重置失败则提前返回。
        """
        # 修正：使用 self.ow.reset() 调用单总线重置方法
        if self.ow.reset() != 0:
            return
        # 修正：使用 self.ow.writebyte() 调用单总线写入字节方法
        self.ow.writebyte(0x03)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(mode)

    def getValue(self):
        """
        获取传感器的值。

        Returns:
            int: 传感器的值，如果单总线重置失败则返回 0。
        """
        value = 0
        # 修正：使用 self.ow.reset() 调用单总线重置方法
        if self.ow.reset() != 0:
            return 0
        # 修正：使用 self.ow.writebyte() 调用单总线写入字节方法
        self.ow.writebyte(0x02)
        # 修正：使用 self.ow.respond() 调用单总线响应方法
        self.ow.respond()
        # 修正：使用 self.ow.readbyte() 调用单总线读取字节方法
        value = self.ow.readbyte()
        # 修正：使用 time.sleep_us() 调用延时方法
        time.sleep_us(10)
        return value
    
    