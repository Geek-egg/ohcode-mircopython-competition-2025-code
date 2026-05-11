# WeSmartIRModule Python 驱动
import openbrother
# 关闭 openbrother 库的调试信息输出
openbrother.osdebug(0)
from openbrother import weonewire
# 从 machine 模块导入 Pin 类
from machine import Pin
# 导入 time 模块用于时间相关操作
import time


class WeSmartIRModule:
    """
    WeSmartIRModule 类的文档字符串，用于控制智能红外模块。

    Attributes:
        port (int): 智能红外模块连接的端口号。
        ow (weonewire): 用于与模块进行单总线通信的对象。
    """
    def __init__(self, port):
        """
        初始化 WeSmartIRModule 类的实例。

        Args:
            port (int): 智能红外模块连接的端口号。
        """
        self.port = port
        self.ow = weonewire(Pin(port))

    def receiver(self, num):
        """
        接收红外信号的方法。

        Args:
            num (int): 发送给模块的命令参数。

        Returns:
            int: 如果单总线复位失败，返回 0；否则执行接收操作。
        """
        # 调用单总线对象的 reset 方法进行复位
        if self.ow.reset() != 0:
            return 0
        # 调用单总线对象的 writebyte 方法写入命令 0x02
        self.ow.writebyte(0x02)
        # 再次调用单总线对象的 reset 方法进行复位
        if self.ow.reset() != 0:
            return 0
        # 调用单总线对象的 writebyte 方法写入命令参数 num
        self.ow.writebyte(num)
        # 延时 10 毫秒
        time.sleep_ms(10)

    def send(self, num):
        """
        发送红外信号的方法。

        Args:
            num (int): 发送给模块的命令参数。

        Returns:
            int: 如果单总线复位失败，返回 0；否则执行发送操作。
        """
        # 调用单总线对象的 reset 方法进行复位
        if self.ow.reset() != 0:
            return 0
        # 调用单总线对象的 writebyte 方法写入命令 0x03
        self.ow.writebyte(0x03)
        # 再次调用单总线对象的 reset 方法进行复位
        if self.ow.reset() != 0:
            return 0
        # 调用单总线对象的 writebyte 方法写入命令参数 num
        self.ow.writebyte(num)
        # 延时 10 毫秒
        time.sleep_ms(10)