import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeGasSensor:
    """
    用于控制OpenBrother的气体传感器模块的类。

    Attributes:
        port (int): 气体传感器模块所连接的端口号。
        ow (weonewire): 单总线对象，用于与传感器进行通信。
    """
    def __init__(self, port):
        """
        初始化气体传感器类。

        Args:
            port (int): 气体传感器模块所连接的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化单总线对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取气体传感器的值。

        Returns:
            int: 气体传感器的值，如果单总线复位失败则返回0。
        """
        value = 0
        # Bug 修复：将 ow 改为 self.ow，以正确引用单总线对象
        if self.ow.reset() != 0:
            return 0
        # Bug 修复：将 ow 改为 self.ow，以正确引用单总线对象
        self.ow.writebyte(0x02)
        # Bug 修复：将 ow 改为 self.ow，以正确引用单总线对象
        self.ow.respond()
        # Bug 修复：将 ow 改为 self.ow，以正确引用单总线对象
        value = self.ow.readbyte()
        # 延时500微秒
        time.sleep_us(500)
        return value