import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeAdapter:
    def __init__(self, port):
        """
        初始化WeAdapter类实例。

        :param port: 端口号
        """
        self.port = port
        # 初始化单总线对象
        self.ow = weonewire(Pin(port))
        # 记录上一次舵机角度，初始值为300
        self.last_angle = 300
        # 记录温度值，初始值为0
        self.temperature = 0

    def servo_write(self, slot, angle):
        """
        向舵机写入角度值。

        :param slot: 舵机插槽号
        :param angle: 舵机角度值
        """
        # 如果当前角度与上次角度相同，则不进行操作
        if self.last_angle == angle:
            return
        # 更新上次角度值
        self.last_angle = angle
        # 确保角度值在0到180之间
        angle = max(0, min(180, angle))
        
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入指令码0x02
        self.ow.writebyte(0x02)
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入插槽号
        self.ow.writebyte(slot)
        # 写入角度值
        self.ow.writebyte(angle)

    def rgbled_write(self, slot, index, red, green, blue):
        """
        向RGB LED写入颜色值。

        :param slot: RGB LED插槽号
        :param index: LED索引
        :param red: 红色通道值
        :param green: 绿色通道值
        :param blue: 蓝色通道值
        """
        # 确保红色通道值在0到255之间
        red = max(0, min(255, red))
        # 确保绿色通道值在0到255之间
        green = max(0, min(255, green))
        # 确保蓝色通道值在0到255之间
        blue = max(0, min(255, blue))
        
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入指令码0x03
        self.ow.writebyte(0x03)
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入插槽号
        self.ow.writebyte(slot)
        # 写入LED索引
        self.ow.writebyte(index)
        # 写入红色通道值
        self.ow.writebyte(red)
        # 写入绿色通道值
        self.ow.writebyte(green)
        # 写入蓝色通道值
        self.ow.writebyte(blue)
        # 延时2000微秒
        time.sleep_us(2000)

    def temperature_read(self, slot):
        """
        读取温度值。

        :param slot: 温度传感器插槽号
        :return: 温度值，保留两位小数
        """
        # 用于存储读取的温度数据
        value = bytearray(2)
        t = 0
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入读取温度的指令码
        self.ow.writebyte(0x04 + slot - 1)
        # 响应单总线操作
        self.ow.respond(self.port)
        # 读取低字节数据
        value[0] = self.ow.readbyte()
        # 读取高字节数据
        value[1] = self.ow.readbyte()
        # 合并高低字节数据
        t = (value[1] << 8) | value[0]
        # 转换为实际温度值
        t = t / 100.0
        # 如果温度值超出有效范围，则返回上次记录的温度值
        if t > 125:
            return round(self.temperature, 2)
        elif t < -55:
            return round(self.temperature, 2)
        # 更新温度值
        self.temperature = t
        # 返回温度值，保留两位小数
        return round(self.temperature, 2)

    def digital_write(self, slot, val):
        """
        向数字引脚写入值。

        :param slot: 数字引脚插槽号
        :param val: 写入的值
        """
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入指令码0x0c
        self.ow.writebyte(0x0c)
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入插槽号
        self.ow.writebyte(slot)
        # 写入值
        self.ow.writebyte(val)

    def digital_read(self, slot):
        """
        读取数字引脚的值。

        :param slot: 数字引脚插槽号
        :return: 读取的值
        """
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入读取数字引脚的指令码
        self.ow.writebyte(0x0d + slot - 1)
        # 响应单总线操作
        self.ow.respond(self.port)
        # 读取值
        value = self.ow.readbyte()
        return value

    def analog_read(self, slot):
        """
        读取模拟引脚的值。

        :param slot: 模拟引脚插槽号
        :return: 读取的低字节值
        """
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入读取模拟引脚的指令码
        self.ow.writebyte(0x08 + slot - 1)
        # 响应单总线操作
        self.ow.respond(self.port)
        # 读取低字节数据
        value1 = self.ow.readbyte()
        # 读取高字节数据（此处未使用）
        value2 = self.ow.readbyte()
        return value1

    def voltage_read(self, slot):
        """
        读取电压值。

        :param slot: 电压传感器插槽号
        :return: 电压值，保留两位小数
        """
        # 单总线复位，如果失败则返回
        if self.ow.reset() != 0:
            return
        # 写入读取电压的指令码
        self.ow.writebyte(0x08 + slot - 1)
        # 响应单总线操作
        self.ow.respond(self.port)
        # 读取低字节数据
        value1 = self.ow.readbyte()
        # 读取高字节数据
        value2 = self.ow.readbyte()
        # 计算电压值并保留两位小数
        return round((value1 << 4 | value2) * 0.0296, 2)
