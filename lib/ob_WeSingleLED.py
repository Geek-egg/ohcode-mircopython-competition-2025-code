# 单 LED 模块的 MicroPython 驱动
"Single LED Module MicroPython Drive"
# 由 Weeemake 提供支持
"Power By Weeemake"

# 导入 openbrother 库
import openbrother
# 关闭 openbrother 库的调试信息输出
openbrother.osdebug(0)

# 从 machine 模块导入 Pin 类
from machine import Pin
# 导入 time 模块用于时间相关操作
import time

class WeSingleLED:
    """
    单 LED 模块的控制类。

    该类用于控制单个 LED 灯的开关状态。

    Attributes:
        port (Pin): 用于控制 LED 的引脚对象。
    """
    def __init__(self, port):
        """
        初始化 WeSingleLED 类。

        Args:
            port (int): 连接 LED 的引脚编号。
        """
        # 将指定引脚设置为输出模式
        self.port = Pin(port, Pin.OUT)

    def turn_on(self):
        """
        打开 LED 灯。

        将连接 LED 的引脚输出高电平，从而点亮 LED。
        """
        # 将引脚输出值设置为 1（高电平）
        self.port.value(1)

    def turn_off(self):
        """
        关闭 LED 灯。

        将连接 LED 的引脚输出低电平，从而熄灭 LED。
        """
        # 将引脚输出值设置为 0（低电平）
        self.port.value(0)
