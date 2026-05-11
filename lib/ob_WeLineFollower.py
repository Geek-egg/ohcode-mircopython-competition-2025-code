import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeLineFollower:
    """
    用于控制OpenBrother的WeLineFollower模块的类。

    Attributes:
        port (int): WeLineFollower模块的端口号。
        S1 (int): 传感器1的数据。
        S2 (int): 传感器2的数据。
        S3 (int): 传感器3的数据。
        S4 (int): 传感器4的数据。
        ow (weonewire): WeLineFollower模块的weonewire对象。
    """
    def __init__(self, port):
        """
        初始化循迹模块类。

        Args:
            port (int): WeLineFollower模块的端口号。
        """
        self.port = port
        # 初始化四个传感器的数据为0
        self.S1 = 0
        self.S2 = 0
        self.S3 = 0
        self.S4 = 0
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def updateData(self):
        """
        更新四个传感器的数据。

        Returns:
            int: 如果重置失败返回0，成功则继续更新数据。
        """
        # 原代码中reset等函数调用有误，应使用self.ow对象调用
        if self.ow.reset() != 0:
            return 0
        # 向设备写入命令0x02
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 依次读取四个传感器的数据
        self.S1 = self.ow.readbyte()
        self.S2 = self.ow.readbyte()
        self.S3 = self.ow.readbyte()
        self.S4 = self.ow.readbyte()
        # 延时100微秒
        time.sleep_us(100)