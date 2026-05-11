import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_We130DCMotor:
    """
    用于控制OpenBrother的We130DCMotor模块的类。

    Attributes:
        ow (weonewire): We130DCMotor模块的weonewire对象。
        port (int): We130DCMotor模块的端口号。
        last_speed (int): 上一次设置的电机速度，用于避免重复设置相同速度。
    """

    def __init__(self, port):
        # 初始化电机控制类，传入端口号
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        # 初始化上一次的速度为None
        self.last_speed = None

    def run(self, speed):
        # 如果当前速度与上一次速度相同，则不进行操作直接返回
        if self.last_speed == speed:
            return
        # 更新上一次的速度为当前速度
        self.last_speed = speed
        # 限制速度范围在 -255 到 255 之间
        speed = max(-255, min(255, speed))
        if speed >= 0:
            # 正向速度映射到 0-100 范围
            speed = int(speed / 2.55)
        else:
            # 反向速度映射到 100-200 范围
            speed = int(100 - speed / 2.55)

        # 重置总线，如果重置失败则返回
        if self.ow.reset() != 0:
            return
        # 向总线写入命令 0x02
        self.ow.writebyte(0x02)
        # 再次重置总线，如果重置失败则返回
        if self.ow.reset() != 0:
            return
        # 向总线写入速度值
        self.ow.writebyte(speed)
        # 延时100微秒
        time.sleep_us(100)
