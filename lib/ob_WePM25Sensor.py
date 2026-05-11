import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WePM25Sensor:
    """
    用于控制 OpenBrother 的 WePM25Sensor 模块的类。

    Attributes:
        port (int): WePM25Sensor 模块的端口号。
        ow (weonewire): WePM25Sensor 模块的 weonewire 对象。
    """

    def __init__(self, port):
        """
        初始化 PM2.5 传感器类。

        Args:
            port (int): WePM25Sensor 模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化 weonewire 对象
        self.ow = weonewire(Pin(port))

    def setFanLaser(self, isOn):
        """
        设置风扇和激光的开关状态。

        Args:
            isOn: 开关状态，传入合适的值来控制开关。

        Returns:
            int: 如果重置总线失败返回 0，否则执行写入操作。
        """
        # 重置总线，如果失败则返回 0
        if self.ow.reset() != 0:
            return 0
        # 发送设置命令
        self.ow.writebyte(0x02)
        # 再次重置总线，如果失败则返回 0
        if self.ow.reset() != 0:
            return 0
        # 发送开关状态
        self.ow.writebyte(isOn)

    def readPm1_0Concentration(self):
        """
        读取 PM1.0 的浓度（单位：ug/m^3）。

        Returns:
            int: PM1.0 的浓度值，如果重置总线失败返回 0。
        """
        # 用于存储传感器返回的 2 字节数据
        data_in = bytearray(2)
        value = 0
        # 重置总线，如果失败则返回 0
        if self.ow.reset() != 0:
            return 0
        # 发送读取 PM1.0 浓度的命令
        self.ow.writebyte(0x03)
        # 获取响应
        self.ow.respond()
        # 读取 2 字节数据
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        # 将 2 字节数据合并为一个整数
        value = (data_in[0] << 8) | data_in[1]
        # 延时 10 微秒
        time.sleep_us(10)
        return value

    def readPm2_5Concentration(self):
        """
        读取 PM2.5 的浓度（单位：ug/m^3）。

        Returns:
            int: PM2.5 的浓度值，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x04)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def readPm10Concentration(self):
        """
        读取 PM10 的浓度（单位：ug/m^3）。

        Returns:
            int: PM10 的浓度值，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x05)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read0_3NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 0.3um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 0.3um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x06)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read0_5NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 0.5um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 0.5um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x07)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read1_0NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 1.0um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 1.0um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x08)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read2_5NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 2.5um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 2.5um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x09)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read5_0NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 5.0um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 5.0um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x0A)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value

    def read10NumIn100ml(self):
        """
        读取 0.1L 空气中直径在 10um 的颗粒物个数。

        Returns:
            int: 0.1L 空气中直径在 10um 的颗粒物个数，如果重置总线失败返回 0。
        """
        data_in = bytearray(2)
        value = 0
        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x0B)
        self.ow.respond()
        data_in[0] = self.ow.readbyte()
        data_in[1] = self.ow.readbyte()
        value = (data_in[0] << 8) | data_in[1]
        time.sleep_us(10)
        return value
        
        