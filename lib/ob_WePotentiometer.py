import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WePotentiometer:
    """
    用于控制OpenBrother的电位器模块的类。

    Attributes:
        port (int): 电位器模块连接的端口号。
        ow (weonewire): 用于与电位器模块进行单总线通信的对象。
    """
    def __init__(self, port):
        """
        初始化电位器类。

        Args:
            port (int): 电位器模块连接的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取电位器的值。

        Returns:
            int: 电位器的值，如果单总线复位失败则返回0。
        """
        value = 0
        # 原代码中reset、writebyte等函数调用错误，应使用self.ow调用
        # 尝试重置单总线，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 向设备写入命令0x02
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 读取一个字节的数据
        value = self.ow.readbyte()
        # 延时100微秒
        time.sleep_us(100)
        return value