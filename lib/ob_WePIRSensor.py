import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WePIRSensor:
    """
    用于控制 OpenBrother 的 WePIRSensor 模块的类。

    Attributes:
        port (int): WePIRSensor 模块的端口号。
        ow (weonewire): WePIRSensor 模块的 weonewire 对象。
    """
    def __init__(self, port):
        """
        初始化 PIR 传感器类。

        Args:
            port (int): WePIRSensor 模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化 weonewire 对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取 PIR 传感器的值。

        Returns:
            int: PIR 传感器的值，如果重置失败则返回 0。
        """
        value = 0
        # Bug 修复：调用 self.ow 的方法而非未定义的函数
        if self.ow.reset() != 0:
            return 0
        # Bug 修复：调用 self.ow 的方法而非未定义的函数
        self.ow.writebyte(0x02)
        # Bug 修复：调用 self.ow 的方法而非未定义的函数
        self.ow.respond()
        # Bug 修复：调用 self.ow 的方法而非未定义的函数
        value = self.ow.readbyte()
        # Bug 修复：使用正确的 time 模块方法
        time.sleep_us(10)
        return value