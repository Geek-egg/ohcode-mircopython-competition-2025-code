import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time
import math  # 原代码中使用了math.log2，需要导入math模块

class ob_We4LEDButton:
    """
    用于控制OpenBrother的We4LEDButton模块的类。

    Attributes:
        port (int): We4LEDButton模块的端口号。
        ow (weonewire): We4LEDButton模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化按钮类。

        Args:
            port (int): We4LEDButton模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def getValue(self):
        """
        获取按钮的原始值。

        Returns:
            int: 按钮的原始值，如果重置失败则返回0。
        """
        value = 0
        # 尝试重置单总线，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 向设备写入命令0x02
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 读取一个字节的数据
        value = self.ow.readbyte()
        if value != 0:
            # 如果值不为0，计算对应的按钮编号
            value = int(math.log2(value) + 1)
        # 延时10微秒
        time.sleep_us(10)
        return value

    def openLED(self, ledNum):
        """
        打开指定编号的LED灯。

        Args:
            ledNum (int): 要打开的LED灯的编号（1-4）。
        """
        # 根据LED编号计算对应的二进制值
        if ledNum == 1:
            value = 1
        elif ledNum == 2:
            value = 2
        elif ledNum == 3:
            value = 4
        elif ledNum == 4:
            value = 8
        else:
            return  # 无效的LED编号，直接返回

        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x03
        self.ow.writebyte(0x03)
        # 再次重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入要打开的LED灯的二进制值
        self.ow.writebyte(value)

    def closeLED(self, ledNum):
        """
        关闭指定编号的LED灯。

        Args:
            ledNum (int): 要关闭的LED灯的编号（1-4）。
        """
        # 根据LED编号计算对应的二进制值
        if ledNum == 1:
            value = 1
        elif ledNum == 2:
            value = 2
        elif ledNum == 3:
            value = 4
        elif ledNum == 4:
            value = 8
        else:
            return  # 无效的LED编号，直接返回

        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x04
        self.ow.writebyte(0x04)
        # 再次重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入要关闭的LED灯的二进制值
        self.ow.writebyte(value)

    def setLED(self, index, isOn):
        """
        设置指定编号的LED灯的开关状态。

        Args:
            index (int): 要设置的LED灯的编号（1-4）。
            isOn (bool): 是否打开LED灯。
        """
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 根据isOn的值写入相应的命令（打开为0x03，关闭为0x04）
        self.ow.writebyte(0x03 if isOn else 0x04)
        # 再次重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return

        # 根据index计算对应的二进制值
        value = (1 << (index - 1)) if index else 0xF
        # 向设备写入二进制值
        self.ow.writebyte(value)
    