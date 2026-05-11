import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeDCMotor:
    """
    板载电机，借助一颗STC控制，使用单总线与STC通信，等待STC固件中
    """

    def __init__(self, port):
        """
        初始化直流电机控制类。

        Args:
            port (int): 电机连接的端口号，取值为1或2。
        """
        self.port = port
        
        # 记录上一次设置的电机速度
        self.last_speed = 300

        self.ow = weonewire(Pin(port))

    def run(self, speed):
        """
        控制电机以指定速度运行。

        Args:
            speed (int): 电机的运行速度，取值范围为 -255 到 255。
                         正值表示正转，负值表示反转，0表示停止。
        """
        # 确保速度值在 -255 到 255 之间
        speed = max(-255, min(255, speed))
        # 如果速度没有变化，则直接返回
        if self.last_speed == speed:
            return
        # 更新上一次的速度记录
        self.last_speed = speed

        if speed >= 0:
            # 正转逻辑
            pass

        else:
            # 反转逻辑
            pass
