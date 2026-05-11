import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeBarometerSensor:
    """
    用于控制OpenBrother的WeBarometerSensor模块的类。

    Attributes:
        ow (weonewire): WeBarometerSensor模块的weonewire对象。
        port (int): WeBarometerSensor模块的端口号。
        barometer_value (float): 存储上一次有效的气压值。
    """

    def __init__(self, port):
        """
        初始化气压传感器类。

        Args:
            port (int): WeBarometerSensor模块的端口号。
        """
        # 初始化气压传感器类，传入端口号
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        # 存储上一次有效的气压值
        self.barometer_value = 0  

    def getValue(self):
        """
        获取气压传感器的当前气压值。

        Returns:
            float: 当前有效的气压值，如果读取失败或值无效则返回上一次的有效值。
        """
        # 初始化气压值
        value = 0
        # 用于存储传感器返回的4字节数据
        BarometerData = bytearray(4)  

        # 重置传感器，如果失败则返回0
        if self.ow.reset() != 0:
            return 0

        # 发送读取命令(0x03)
        self.ow.writebyte(0x03)
        # 获取响应
        self.ow.respond()

        # 读取4字节数据
        BarometerData[0] = self.ow.readbyte()
        BarometerData[1] = self.ow.readbyte()
        BarometerData[2] = self.ow.readbyte()
        BarometerData[3] = self.ow.readbyte()

        # 将4字节数据转换为气压值
        value = BarometerData[0] + (BarometerData[1] << 8) + (BarometerData[2] << 16) + (BarometerData[3] << 24)
        # 转换单位
        value = value / 100  

        # 数值验证：如果超出合理范围(80kPa-150kPa)则返回上一次的有效值
        if value > 150000 or value < 80000:
            return self.barometer_value

        # 更新上一次有效的气压值
        self.barometer_value = value
        return self.barometer_value
    