import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeColorSensor:
    """
    用于控制OpenBrother的WeColorSensor模块的类。

    Attributes:
        port (int): WeColorSensor模块的端口号。
        ow (weonewire): WeColorSensor模块的weonewire对象。
        red_value (float): 红色通道值。
        green_value (float): 绿色通道值。
        blue_value (float): 蓝色通道值。
        light_value (float): 光强值。
        wb_flag (bool): 白平衡标志，用于标记是否进行了白平衡操作。
    """

    def __init__(self, port):
        """
        初始化颜色传感器类。

        Args:
            port (int): WeColorSensor模块的端口号。
        """
        self.port = port
        self.red_value = 0
        self.green_value = 0
        self.blue_value = 0
        self.light_value = 0
        self.wb_flag = False
        self.ow = weonewire(Pin(port))

    def updateData(self):
        """
        更新颜色传感器的数据，包括红、绿、蓝通道值和光强值。

        Returns:
            int: 如果单总线复位失败，返回 0；否则更新数据并返回 None。
        """
        color_data = [0, 0, 0, 0, 0, 0, 0, 0]
        # 尝试重置单总线，如果失败则返回 0
        if self.ow.reset() != 0:
            return 0
        # 向设备写入命令 0x02
        self.ow.writebyte(0x02)
        # 等待设备响应
        self.ow.respond()
        # 依次读取 8 个字节的数据
        for i in range(8):
            color_data[i] = self.ow.readbyte()
        # 延时 500 微秒
        time.sleep_us(500)
        # 组合高低字节数据得到完整的红、绿、蓝通道值和光强值
        self.red_value = (color_data[1] << 8) | color_data[0]
        self.green_value = (color_data[3] << 8) | color_data[2]
        self.blue_value = (color_data[5] << 8) | color_data[4]
        self.light_value = (color_data[7] << 8) | color_data[6]

    def showRedData(self):
        """
        获取红色通道值。

        Returns:
            float: 红色通道值。
        """
        return self.red_value

    def showGreenData(self):
        """
        获取绿色通道值，根据白平衡标志进行调整。

        Returns:
            int: 如果进行了白平衡，返回原始绿色通道值；否则返回调整后的绿色通道值。
        """
        if self.wb_flag:
            return self.green_value
        else:
            return int(self.green_value / 2.2)

    def showBlueData(self):
        """
        获取蓝色通道值，根据白平衡标志进行调整。

        Returns:
            int: 如果进行了白平衡，返回原始蓝色通道值；否则返回调整后的蓝色通道值。
        """
        if self.wb_flag:
            return self.blue_value
        else:
            return int(self.blue_value / 1.2)

    def showColorData(self):
        """
        获取光强值。

        Returns:
            float: 光强值。
        """
        return self.light_value

    def whiteBalance(self):
        """
        执行白平衡操作。

        Returns:
            None: 如果单总线复位失败，直接返回；否则执行白平衡操作并设置白平衡标志。
        """
        if self.ow.reset() != 0:
            return
        # 向设备写入命令 0x04
        self.ow.writebyte(0x04)
        # 设置白平衡标志为 True
        self.wb_flag = True

    def setLight(self, isOn):
        """
        控制传感器的照明灯光开关。

        Args:
            isOn (bool): 是否打开灯光。

        Returns:
            None: 如果单总线复位失败，直接返回；否则执行灯光开关操作。
        """
        if self.ow.reset() != 0:
            return
        # 向设备写入命令 0x03
        self.ow.writebyte(0x03)
        if self.ow.reset() != 0:
            return
        # 向设备写入灯光开关状态
        self.ow.writebyte(int(isOn))
        
        