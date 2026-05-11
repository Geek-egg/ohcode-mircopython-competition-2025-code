# 描述：WeRelayModule Python驱动
"WeRelayModule Python Drive"

import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeRelay:
    """
    WeRelay类的文档字符串。用于控制继电器模块。

    Attributes:
        port (int): 继电器模块连接的端口号。
        ow (weonewire): 用于与继电器模块通信的单总线对象。
    """
    def __init__(self, port):
        """
        初始化WeRelay类的实例。

        Args:
            port (int): 继电器模块连接的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化单总线对象
        self.ow = weonewire(Pin(port))

    def connectNC(self):
        """
        将继电器连接到常闭（NC）状态。

        调用setStatus方法并传入1以设置继电器为常闭状态。
        """
        self.setStatus(1)

    def connectON(self):
        """
        将继电器连接到常开（ON）状态。

        调用setStatus方法并传入0以设置继电器为常开状态。
        """
        self.setStatus(0)

    def setStatus(self, value):
        """
        设置继电器的状态。

        Args:
            value (int): 要设置的继电器状态值，0 或 1。

        Returns:
            int: 如果单总线复位失败，返回 0；否则无返回值。
        """
        # 修正：使用 self.ow.reset() 进行单总线复位
        if self.ow.reset() != 0:
            return 0
        # 修正：使用 self.ow.writebyte() 写入字节
        self.ow.writebyte(0x02)
        # 修正：使用 self.ow.reset() 进行单总线复位
        if self.ow.reset() != 0:
            return 0
        # 修正：使用 self.ow.writebyte() 写入字节
        self.ow.writebyte(value)
        # 延时10毫秒
        time.sleep_ms(10)