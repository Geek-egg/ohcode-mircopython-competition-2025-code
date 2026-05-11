import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time



class ob_WeGestureSensor:
    """
    用于控制OpenBrother的WeGestureSensor模块的类。

    Attributes:
        port (int): WeGestureSensor模块的端口号。
        ow (weonewire): WeGestureSensor模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化手势传感器类。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        
        
    def getValue(self):
        """
        获取手势传感器的值。
        Returns:
            int: 手势传感器返回的值，如果复位失败则返回0。
        """
        value = 0
        # 调用ow对象的reset方法进行单总线复位，若失败则返回0
        if self.ow.reset()!= 0:
            return
        # 调用ow对象的writebyte方法写入命令0x02
        self.ow.writebyte(0x02)
        # 调用ow对象的respond方法等待设备响应
        self.ow.respond()
        # 调用ow对象的readbyte方法读取一个字节的数据
        value = self.ow.readbyte()
        # 延时10微秒
        time.sleep_us(250)
        return value