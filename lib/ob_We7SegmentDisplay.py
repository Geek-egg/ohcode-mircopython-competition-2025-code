import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_We7SegmentDisplay:
    """
    用于控制OpenBrother的We7SegmentDisplay模块的类。

    Attributes:
        ow (weonewire): We7SegmentDisplay模块的weonewire对象。
        port (int): We7SegmentDisplay模块的端口号。
    """

    def __init__(self, port):
        # 初始化数码管显示类，传入端口号
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def showNumber(self, number):
        # 初始化显示数字的数组，默认值为0x40
        _number = [0x40, 0x40, 0x40, 0x40]

        # 限制数字范围，避免超出显示范围
        if number >= 9999:
            number = 9999
        elif number <= -999:
            number = -999
        elif number == 0:
            number = 0

        # 将数字转换为字符串
        num_str = str(float(number))

        # 处理整数部分
        if (eval(num_str[0:5]) % 1) == 0:
            num_str = int(eval(num_str[0:5]))
        else:
            num_str = eval(num_str[0:5])
        num_str = str(num_str)

        # 查找小数点的位置
        dot_position = num_str.find('.')
        # 获取字符串的长度
        num_str_lenght = len(num_str)

        # 去除多余的末尾0
        if num_str_lenght > 6:
            for i in range(num_str_lenght - 2, dot_position + 1, -1):
                if num_str[i] == '0':
                    num_str = num_str[0:i]
                else:
                    break

        # 去除小数点
        if dot_position > 0:
            num_str = num_str.replace('.', '')

        # 更新字符串长度
        num_str_lenght = len(num_str)

        # 将字符串转换为显示数组
        for i in range(0, num_str_lenght):
            if num_str[num_str_lenght - 1 - i] == '-':
                _number[3 - i] = 0x10
            else:
                _number[3 - i] = eval(num_str[num_str_lenght - 1 - i])

        # 处理小数点显示
        if dot_position > 0:
            _number[dot_position + 4 - len(num_str) - 1] = _number[dot_position + 4 - len(num_str) - 1] | 0x20

        # 重置总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 发送命令字节
        self.ow.writebyte(0x02)

        # 重置总线，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 发送显示数据
        self.ow.writebyte(_number[0])
        self.ow.writebyte(_number[1])
        self.ow.writebyte(_number[2])
        self.ow.writebyte(_number[3])
        # 延时100微秒
        time.sleep_us(100)