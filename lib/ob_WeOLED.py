import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeOLED:
    """
    用于控制OpenBrother的WEOLED模块的类。

    Attributes:
        port (int): WEOLED模块的端口号。
        ow (weonewire): WEOLED模块的weonewire对象。
        charSize (int): 字符大小，默认为8。
        digits_num (int): 小数位数，默认为2。
    """

    def __init__(self, port):
        """
        初始化OLED类。

        Args:
            port (int): WEOLED模块连接的端口号。
        """
        self.port = port  # 通信端口
        self.charSize = 8  # 字符大小，默认为8
        self.digits_num = 2  # 小数位数，默认为2
        self.ow = weonewire(Pin(port))  # 初始化weonewire对象，用于与WEOLED模块进行通信

    def setSize(self, size):
        """
        设置字符大小。

        Args:
            size (int): 要设置的字符大小。
        """
        self.charSize = size

    def setdigits(self, num):
        """
        设置小数位数。

        Args:
            num (int): 要设置的小数位数。
        """
        self.digits_num = num

    def clearScreen(self):
        """
        清空屏幕。
        """
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x04
        self.ow.writebyte(0x04)
        # 延时3000微秒
        time.sleep_us(3000)

    def fullScreen(self):
        """
        全屏显示。
        """
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x06
        self.ow.writebyte(0x06)
        # 延时3000微秒
        time.sleep_us(3000)

    def showString(self, X_position, Y_position, string):
        """
        显示字符串。

        Args:
            X_position (int): X坐标。
            Y_position (int): Y坐标。
            string (str): 要显示的字符串。
        """
        # 确保string是字符串类型
        if not isinstance(string, str):
            string = str(string)

        # 预处理字符串，转换为字符数组
        char_array = []
        for char in string:
            char_value = ord(char)
            if char_value > 127:
                char_value = char_value - 256
            char_array.append(char_value)

        # 发送命令和数据
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x02
        self.ow.writebyte(0x02)
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入字符大小
        self.ow.writebyte(self.charSize)
        # 向设备写入X坐标
        self.ow.writebyte(X_position)
        # 向设备写入Y坐标
        self.ow.writebyte(Y_position)

        # 发送字符数组
        for char_value in char_array:
            self.ow.writebyte(char_value)

        # 发送结束符
        self.ow.writebyte(0)
        # 延时3000微秒
        time.sleep_us(3000)

    def show8dot(self, X_position, Y_position, buffer):
        """
        显示8x8点阵。

        Args:
            X_position (int): X坐标。
            Y_position (int): Y坐标。
            buffer (int): 点阵数据。
        """
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x03
        self.ow.writebyte(0x03)
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入X坐标
        self.ow.writebyte(X_position)
        # 向设备写入Y坐标
        self.ow.writebyte(Y_position)
        # 向设备写入点阵数据
        self.ow.writebyte(buffer)
        # 延时3000微秒
        time.sleep_us(3000)

    def sendNum(self, X_position, Y_position, Num):
        """
        发送单个数字。

        Args:
            X_position (int): X坐标。
            Y_position (int): Y坐标。
            Num (int): 要显示的数字。
        """
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入命令0x05
        self.ow.writebyte(0x05)
        # 重置单总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 向设备写入字符大小
        self.ow.writebyte(self.charSize)
        # 向设备写入X坐标
        self.ow.writebyte(X_position)
        # 向设备写入Y坐标
        self.ow.writebyte(Y_position)
        # 向设备写入要显示的数字
        self.ow.writebyte(Num)
        # 延时3000微秒
        time.sleep_us(3000)

    def showNum(self, X_position, Y_position, Num):
        """
        显示数字（包括整数和小数）。

        Args:
            X_position (int): X坐标。
            Y_position (int): Y坐标。
            Num (float): 要显示的数字。
        """
        num_decimal = 0  # 小数部分
        num_integer = 0  # 整数部分
        num_data = 1000000000  # 用于整数分解
        digits_count = 0  # 小数位计数器

        # 处理0的情况
        if Num == 0:
            self.sendNum(X_position, Y_position, 0)
        else:
            # 处理负数
            if Num < 0:
                self.sendNum(X_position, Y_position, -3)  # 显示负号
                X_position += 8
                Num = -Num

            num_integer = int(Num)
            num_decimal = Num - num_integer

            # 处理整数部分
            if num_integer >= 1:
                # 找到最高位
                while (num_integer // num_data) == 0:
                    num_data = num_data // 10
                # 逐位显示整数
                while num_data > 1:
                    self.sendNum(X_position, Y_position, num_integer // num_data)
                    num_integer = num_integer % num_data
                    num_data = num_data // 10
                    X_position += 8
                self.sendNum(X_position, Y_position, num_integer)
                X_position += 8

                # 处理小数部分
                if num_decimal > 0:
                    digits_count = 0
                    while digits_count < self.digits_num:
                        if digits_count == 0:
                            self.sendNum(X_position, Y_position, -2)  # 显示小数点
                            X_position += 8
                        self.sendNum(X_position, Y_position, int(num_decimal * 10))
                        num_decimal = num_decimal * 10 - int(num_decimal * 10)
                        X_position += 8
                        digits_count += 1
            else:
                # 处理小于1的小数
                digits_count = 0
                self.sendNum(X_position, Y_position, 0)
                X_position += 8
                self.sendNum(X_position, Y_position, -2)  # 显示小数点
                X_position += 8
                while digits_count < self.digits_num:
                    self.sendNum(X_position, Y_position, int(num_decimal * 10))
                    num_decimal = num_decimal * 10 - int(num_decimal * 10)
                    X_position += 8
                    digits_count += 1
      