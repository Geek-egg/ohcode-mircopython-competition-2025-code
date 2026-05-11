import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeJoystick:
    """
    用于控制OpenBrother的WeJoystick模块的类。

    Attributes:
        port (int): WeJoystick模块连接的端口号。
        X (int): 摇杆X轴的当前值，初始值为128。
        Y (int): 摇杆Y轴的当前值，初始值为128。
    """
    def __init__(self, port):
        """
        初始化ob_WeJoystick类。

        Args:
            port (int): WeJoystick模块连接的端口号。
        """
        self.port = port
        # 初始化摇杆X轴的值
        self.X = 128
        # 初始化摇杆Y轴的值
        self.Y = 128
        
        self.ow = weonewire(Pin(self.port))

    def updateData(self):
        """
        更新摇杆的X轴和Y轴数据。

        如果单总线重置失败，则返回0；否则，更新X轴和Y轴的值。

        Returns:
            int: 若单总线重置失败返回0，成功则无返回值。
        """
        # 这里应该调用weonewire对象的方法，而不是直接调用reset等函数
        # 先创建weonewire对象
        
        # 重置单总线，若失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 向设备写入命令0x02
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 读取X轴的值
        self.X = self.ow.readbyte()
        # 读取Y轴的值
        self.Y = self.ow.readbyte()
        # 延时100微秒
        time.sleep_us(100)