import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeLEDPanelMatrix:
    def __init__(self, port):
        """
        初始化LED面板矩阵类。

        Args:
            port (int): LED面板矩阵模块的端口号。
        """
        self.port = port
        # 初始化触摸状态，使用传入的端口号创建weonewire对象
        self.ow = weonewire(Pin(port))
        # 初始化LED面板矩阵的状态
        self.panel_width = 21
        self.Display_Buffer = bytearray(21)

    def setBrightness(self, bright):
        """
        设置LED面板矩阵的亮度。

        Args:
            bright (int): 亮度值，范围从0到7。
        """
        # 限制亮度值在0到7之间
        if bright > 7:
            bright = 7
        if bright >= 0:
            bright = 0x88 | bright
        # 调用ow对象的方法进行重置和写入操作
        self.ow.reset()
        self.ow.writebyte(0x06)
        self.ow.reset()
        self.ow.writebyte(bright)
        time.sleep_us(3000)

    def clearScreen(self):
        """
        清空LED面板矩阵的显示内容。
        """
        for i in range(0, self.panel_width):
            self.Display_Buffer[i] = 0
            self.showLine(i, 0)
        # 调用ow对象的方法进行重置和写入操作
        self.ow.reset()
        self.ow.writebyte(0x05)
        time.sleep_us(5000)

    def showBitmap(self, x, y, data):
        """
        在LED面板矩阵上显示位图。

        Args:
            x (int): 位图显示的起始x坐标。
            y (int): 位图显示的起始y坐标。
            data (list): 位图数据。
        """
        # 调用ow对象的方法进行重置和写入操作
        self.ow.reset()
        self.ow.writebyte(0x02)
        self.ow.reset()
        for i in range(-x, self.panel_width - x):
            value = 0
            if 0 <= i and i < self.panel_width:
                if y >= 0:
                    value = data[i] << y
                else:
                    value = data[i] >> -y
            self.ow.writebyte(value)

    def showLine(self, x, buffer):
        """
        在指定行显示数据。

        Args:
            x (int): 行号。
            buffer (int): 要显示的数据。
        """
        if x < 0 or x >= self.panel_width:
            return
        # 调用ow对象的方法进行重置和写入操作
        self.ow.reset()
        self.ow.writebyte(0x03)
        self.ow.reset()
        self.ow.writebyte(x)
        self.ow.writebyte(buffer)

    def writeChar(self, x, y, buffer):
        """
        在指定位置写入字符。

        Args:
            x (int): 字符显示的x坐标。
            y (int): 字符显示的y坐标。
            buffer (int): 字符数据。
        """
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(0x07)
        if self.ow.reset() != 0:
            return
        self.ow.writebyte(x)
        self.ow.writebyte(y)
        self.ow.writebyte(buffer)
        time.sleep_us(3000)

    def turnOnDot(self, x, y):
        """
        点亮指定位置的点。

        Args:
            x (int): 点的x坐标。
            y (int): 点的y坐标。
        """
        if x > (self.panel_width - 1) or y > (self.panel_width - 1):
            return
        self.Display_Buffer[x] = self.Display_Buffer[x] | (0x01 << y)
        self.showLine(x, self.Display_Buffer[x])

    def turnOffDot(self, x, y):
        """
        熄灭指定位置的点。

        Args:
            x (int): 点的x坐标。
            y (int): 点的y坐标。
        """
        if x > (self.panel_width - 1) or y > (self.panel_width - 1):
            return
        self.Display_Buffer[x] = self.Display_Buffer[x] & (~(0x01 << y))
        self.showLine(x, self.Display_Buffer[x])

    def showString(self, x_position, y_position, str_data):
        """
        在指定位置显示字符串。

        Args:
            x_position (int): 字符串显示的起始x坐标。
            y_position (int): 字符串显示的起始y坐标。
            str_data (str): 要显示的字符串。
        """
        x = 0
        for i in range(0, len(str_data)):
            x = x_position + i * 6
            if x <= -6:
                continue
            if x >= self.panel_width:
                break
            v = ord(str_data[i])
            if v == 0:
                while x < self.panel_width:
                    self.showLine(x, 0)
                    x = x + 1
                break
            if v <= 32 or v >= 127:
                self.writeChar(x, 0, 3)
                continue
            self.writeChar(x, y_position, v - 33)
        while x_position > 0:
            x_position = x_position - 1
            self.showLine(x_position, 0)

    def showNumber(self, number):
        """
        在LED面板矩阵上显示数字。

        Args:
            number (int or float): 要显示的数字。
        """
        _number = [3, 3, 3, 3]
        # 限制数字范围
        if number >= 9999:
            number = 9999
        elif number <= -999:
            number = -999
        elif number == 0:
            number = 0
        num_str = str(float(number))
        # 处理小数部分
        if (eval(num_str[0:5]) % 1) == 0:
            num_str = int(eval(num_str[0:5]))
        else:
            num_str = eval(num_str[0:5])
        num_str = str(num_str)
        dot_position = num_str.find('.')
        num_str_lenght = len(num_str)
        # 去除多余的0
        if num_str_lenght > 6:
            for i in range(num_str_lenght - 2, dot_position + 1, -1):
                if num_str[i] == '0':
                    num_str = num_str[0:i]
                else:
                    break
        if dot_position > 0:
            num_str = num_str.replace('.', '')
        num_str_lenght = len(num_str)
        # 转换数字为显示格式
        for i in range(0, num_str_lenght):
            if num_str[num_str_lenght - 1 - i] == '-':
                _number[3 - i] = 12
            else:
                _number[3 - i] = int(num_str[num_str_lenght - 1 - i]) + 15
        if dot_position > 0:
            dot_position = dot_position + 4 - len(num_str)
            for i in range(0, dot_position):
                self.writeChar(-1 + i * 5, 0, _number[i])
            for i in range(0, 4 - dot_position):
                self.writeChar((dot_position - 1) * 5 + 6 + i * 5, 0, _number[dot_position + i])
            self.showLine((dot_position - 1) * 5 + 5, 0x40)
        else:
            for i in range(0, 4):
                self.writeChar(-1 + i * 5, 0, _number[i])