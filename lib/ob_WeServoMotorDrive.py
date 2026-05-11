import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class WeServoMotorDrive:
    """
    WeServoMotorDrive类用于控制舵机驱动模块和RGB LED。

    Attributes:
        port (int): 连接舵机驱动模块的端口号。
        ow (weonewire): 单总线对象，用于与设备通信。
        last_angle (int): 上次设置的舵机角度，初始值为300。
    """
    def __init__(self, port):
        # 初始化端口号
        self.port = port
        # 使用指定端口初始化单总线对象
        self.ow = weonewire(Pin(port))
        # 记录上次设置的舵机角度，初始值为300
        self.last_angle = 300

    def servo_write(self, slot, angle):
        """
        设置指定插槽的舵机角度。

        Args:
            slot (int): 舵机插槽编号。
            angle (int): 要设置的舵机角度，范围为0到180度。

        Returns:
            None: 如果角度未改变或单总线复位失败，则不进行操作。
        """
        # 如果角度与上次相同，不进行操作
        if self.last_angle == angle:
            return
        # 更新上次设置的角度
        self.last_angle = angle
        # 确保角度在0到180度之间
        angle = max(0, min(180, angle))

        # 原代码中reset和writebyte调用错误，应使用self.ow对象
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x02)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(slot)
        self.ow.writebyte(angle)

    def rgbled_write(self, slot, index, red, green, blue):
        """
        设置指定插槽和索引的RGB LED颜色。

        Args:
            slot (int): RGB LED插槽编号。
            index (int): RGB LED索引编号。
            red (int): 红色通道值，范围为0到255。
            green (int): 绿色通道值，范围为0到255。
            blue (int): 蓝色通道值，范围为0到255。

        Returns:
            None: 如果单总线复位失败，则不进行操作。
        """
        # 确保红、绿、蓝通道值在0到255之间
        red = max(0, min(255, red))
        green = max(0, min(255, green))
        blue = max(0, min(255, blue))

        # 原代码中reset和writebyte调用错误，应使用self.ow对象
        # 原代码中sleep_us调用错误，应使用time模块的sleep_us
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x03)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(slot)
        self.ow.writebyte(index)
        self.ow.writebyte(red)
        self.ow.writebyte(green)
        self.ow.writebyte(blue)
        time.sleep_us(2000)
        