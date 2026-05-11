import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeUltrasonicSensor:
    """
    用于控制OpenBrother的超声波传感器模块的类。

    Attributes:
        port (int): 超声波传感器模块连接的端口号。
        ow (weonewire): 超声波传感器模块的weonewire对象。
        rgb_data1 (list): 第一个RGB灯的颜色数据，格式为 [red, green, blue]。
        rgb_data2 (list): 第二个RGB灯的颜色数据，格式为 [red, green, blue]。
    """

    def __init__(self, port):
        """
        初始化超声波传感器类。

        Args:
            port (int): 超声波传感器模块连接的端口号。
        """
        # Bugfix: 将 slef 改为 self
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))
        self.rgb_data1 = [0, 0, 0]
        self.rgb_data2 = [0, 0, 0]

    def distanceCM(self):
        """
        测量超声波传感器到目标的距离，单位为厘米。

        Returns:
            float: 测量到的距离，精确到小数点后两位，最大返回值为500。
        """
        data1 = 0
        data2 = 0
        distance = 0

        # 重置传感器，如果失败则返回0
        if self.ow.reset() != 0:
            return 0
        # 发送读取距离的命令
        self.ow.writebyte(0x02)
        # Bugfix: 将 slef 改为 self
        self.ow.respond()
        # 读取低字节数据
        data1 = self.ow.readbyte()
        # 读取高字节数据
        data2 = self.ow.readbyte()
        # 合并高低字节数据
        distance = (data2 << 8) | data1
        # 转换为厘米单位
        distance = distance / 17.57
        # Bugfix: 将 sleep_us 改为 time.sleep_us
        time.sleep_us(500)
        # 限制最大距离为500厘米
        if distance > 500:
            return 500
        else:
            return round(distance, 2)

    def rgbShow(self, index, red, green, blue):
        """
        设置超声波传感器模块上的RGB灯的颜色。

        Args:
            index (int): 用于选择要设置的RGB灯，1表示第一个灯，2表示第二个灯，3表示两个灯都设置。
            red (int): 红色通道的值，范围为0-255。
            green (int): 绿色通道的值，范围为0-255。
            blue (int): 蓝色通道的值，范围为0-255。
        """
        if index & 1:
            # 设置第一个RGB灯的颜色数据
            self.rgb_data1 = [red, green, blue]
        if index & 2:
            # 设置第二个RGB灯的颜色数据
            self.rgb_data2 = [red, green, blue]
        if index & 3:
            # 重置传感器，如果失败则返回
            if self.ow.reset() != 0:
                return
            # 发送设置RGB灯颜色的命令
            self.ow.writebyte(0x03)
            # 重置传感器，如果失败则返回0
            if self.ow.reset() != 0:
                return 0
            # 发送第一个RGB灯的颜色数据
            self.ow.writebyte(self.rgb_data1[0])
            self.ow.writebyte(self.rgb_data1[1])
            self.ow.writebyte(self.rgb_data1[2])
            # 发送第二个RGB灯的颜色数据
            self.ow.writebyte(self.rgb_data2[0])
            self.ow.writebyte(self.rgb_data2[1])
            self.ow.writebyte(self.rgb_data2[2])
            # Bugfix: 将 sleep_us 改为 time.sleep_us
            time.sleep_us(500)