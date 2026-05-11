import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeRGB5Module:
    """
    ob_WeRGB5Module 类用于控制 RGB 5 模块。

    Attributes:
        port (int): 模块连接的端口号。
        RGB_DATA (bytearray): 用于存储 RGB 数据的字节数组，长度为 15。
    """
    def __init__(self, port):
        """
        初始化 ob_WeRGB5Module 类。

        Args:
            port (int): 模块连接的端口号。
        """
        self.port = port
        # 初始化存储 RGB 数据的字节数组，每个 RGB 灯需要 3 个字节，共 5 个灯
        self.RGB_DATA = bytearray(15)
        
        self.ow = weonewire(Pin(port))

    def showRGB(self, index, red, green, blue):
        """
        显示指定索引的 RGB 灯颜色。

        Args:
            index (int): 要设置的 RGB 灯索引，0 表示设置所有灯，1-5 表示设置单个灯。
            red (int): 红色通道值，范围 0-255。
            green (int): 绿色通道值，范围 0-255。
            blue (int): 蓝色通道值，范围 0-255。
        """
        if index == 0:
            # 如果 index 为 0，设置所有 RGB 灯的颜色
            for i in range(0, 5):
                # 计算每个 RGB 灯在字节数组中的起始索引
                index = i * 3
                # 设置绿色通道值
                self.RGB_DATA[index] = green
                # 设置红色通道值
                self.RGB_DATA[index + 1] = red
                # 设置蓝色通道值
                self.RGB_DATA[index + 2] = blue
        elif index <= 5:
            # 如果 index 在 1-5 之间，设置指定索引的 RGB 灯颜色
            # 计算指定 RGB 灯在字节数组中的起始索引
            index = (index - 1) * 3
            # 设置绿色通道值
            self.RGB_DATA[index] = green
            # 设置红色通道值
            self.RGB_DATA[index + 1] = red
            # 设置蓝色通道值
            self.RGB_DATA[index + 2] = blue

        # 以下代码存在错误，应该使用 self.port 创建的 weonewire 对象来调用方法
        # 原代码中 reset 和 writebyte 未定义，需要使用 self.ow 对象
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x02)
        if self.ow.reset() != 0:
            return
        for i in range(0, 15):
            self.ow.writebyte(self.RGB_DATA[i])