import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeFunnyTouch:
    """
    用于控制OpenBrother的WeFunnyTouch模块的类。
    """

    def __init__(self, port):
        """
        初始化传感器类。
        Args:
            port (int): WeFunnyTouch模块的端口号。
        """
        self.port = port
        # 初始化触摸状态，使用传入的端口号创建weonewire对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取触摸传感器的值。
        Returns:
            int: 触摸传感器返回的值，如果复位失败则返回0。
        """
        value = 0
        # 调用ow对象的reset方法进行单总线复位，若失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 调用ow对象的writebyte方法写入命令0x02
        self.ow.writebyte(0x02)
        # 调用ow对象的respond方法等待响应
        self.ow.respond()
        # 调用ow对象的readbyte方法读取一个字节的数据
        value = self.ow.readbyte()
        # 延时10微秒
        time.sleep_us(10)
        return value