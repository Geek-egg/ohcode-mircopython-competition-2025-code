import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeCO2Sensor:
    """
    用于控制OpenBrother的WeCO2Sensor模块的类。

    Attributes:
        port (int): WeCO2Sensor模块的端口号。
        ow (weonewire): WeCO2Sensor模块的weonewire对象。
        CO2 (float): 二氧化碳浓度值。
        Temperature (float): 温度值。
        Humidity (float): 湿度值。
        timestamp (int): 数据更新的时间戳。
    """

    def __init__(self, port):
        """
        初始化传感器类。

        Args:
            port (int): WeCO2Sensor模块的端口号。
        """
        self.port = port
        # 初始化二氧化碳浓度值
        self.CO2 = 0xff
        # 初始化温度值
        self.Temperature = 0xff
        # 初始化湿度值
        self.Humidity = 0xff
        # 初始化数据更新时间戳
        self.timestamp = 0

        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def begin(self):
        """
        开始传感器工作。

        如果单总线复位失败，则直接返回。
        向设备写入命令0x02，然后等待50毫秒。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset() != 0:
            return
        # 修正：使用self.ow.writebyte()
        self.ow.writebyte(0x02)
        time.sleep_ms(50)

    def updateData(self):
        """
        更新传感器数据。

        若在5秒内已经更新过数据，则不进行更新。
        重置单总线，写入命令0x03，等待响应，读取6字节的传感器数据。
        计算并更新二氧化碳浓度、温度和湿度值。
        """
        # 以下代码注释掉，若需要限制更新频率可取消注释
        # now = time.ticks_ms()
        # if time.ticks_diff(now, self.timestamp) < 5000:
        #     return
        # self.timestamp = now

        # 修正：使用self.ow.reset()
        if self.ow.reset() != 0:
            return
        # 修正：使用self.ow.writebyte()
        self.ow.writebyte(0x03)
        # 修正：使用self.ow.respond()
        self.ow.respond()
        sensor_data = bytearray(6)
        for i in range(6):
            # 修正：使用self.ow.readbyte()
            sensor_data[i] = self.ow.readbyte()
        # 计算二氧化碳浓度，保留两位小数
        self.CO2 = round(sensor_data[0] << 8 | sensor_data[1], 2)
        # 计算温度，保留两位小数
        self.Temperature = round(-45 + 175 * (sensor_data[2] << 8 | sensor_data[3]) / 65536, 2)
        # 计算湿度，保留两位小数
        self.Humidity = round(100 * (sensor_data[4] << 8 | sensor_data[5]) / 65536, 2)

    def stop(self):
        """
        停止传感器工作。

        如果单总线复位失败，则直接返回。
        向设备写入命令0x04，然后等待50毫秒。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset() != 0:
            return
        # 修正：使用self.ow.writebyte()
        self.ow.writebyte(0x04)
        time.sleep_ms(50)

        
        