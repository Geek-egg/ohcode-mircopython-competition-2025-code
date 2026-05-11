import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeWeight:
    """
    WeWeight 类用于读取重力传感器数据
    这是一个基于单总线通信的重力传感器驱动程序
    """

    def __init__(self, port):
        """
        初始化重力传感器对象

        参数:
            port: 传感器连接的端口号
        """
        self.port = port
        # 初始化单总线对象
        self.ow = weonewire(Pin(port))
        # 初始化尝试次数计数器
        self.updatai = 0

    def read(self):
        """
        读取重力传感器数据

        返回值:
            weight: 返回映射后的重量值(0 - 500范围)
            如果100次尝试都失败，返回0

        工作流程:
            1. 尝试最多100次读取数据
            2. 每次读取4字节数据
            3. 将4字节数据组合成32位整数
            4. 将结果映射到0 - 500范围
        """
        for _ in range(100):
            self.updatai += 1
            if self.updatai >= 100:
                self.updatai = 0
                return 0

            # 重置总线，如果失败则继续下一次循环
            if self.ow.reset() != 0:
                continue

            # 发送读取命令(0x02)
            self.ow.writebyte(0x02)

            # 等待设备响应
            self.ow.respond()

            # 读取4字节数据
            data1 = self.ow.readbyte()
            data2 = self.ow.readbyte()
            data3 = self.ow.readbyte()
            data4 = self.ow.readbyte()

            # 组合4字节数据为32位整数
            weight = (data1 << 24) | (data2 << 16) | (data3 << 8) | data4

            # 映射值范围从0 - 876到0 - 500
            weight = self._map(weight, 0, 876, 0, 500)

            return weight

    def _map(self, x, in_min, in_max, out_min, out_max):
        """
        将数值从一个范围映射到另一个范围

        参数:
            x: 要映射的值
            in_min: 输入范围的最小值
            in_max: 输入范围的最大值
            out_min: 输出范围的最小值
            out_max: 输出范围的最大值

        返回值:
            映射后的值
        """
        return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min
