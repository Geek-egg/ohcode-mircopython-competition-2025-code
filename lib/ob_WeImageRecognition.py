import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeImageRecognition:
    """
    用于图像识别模块的类，提供了与图像识别相关的各种功能。

    Attributes:
        port (int): 模块连接的端口号。
        num (int): 用于存储识别结果的编号。
        angle (int): 用于存储识别结果的角度。
        x_degress (int): 用于存储X轴的角度。
        y_degress (int): 用于存储Y轴的角度。
        z_degress (int): 用于存储Z轴的角度。
        centerX (int): 用于存储识别结果的中心X坐标。
        centerY (int): 用于存储识别结果的中心Y坐标。
        width (int): 用于存储识别结果的宽度。
        high (int): 用于存储识别结果的高度。
        linex1 (int): 用于存储线跟随模式下的第一条线的X坐标。
        linex2 (int): 用于存储线跟随模式下的第二条线的X坐标。
        linex3 (int): 用于存储线跟随模式下的第三条线的X坐标。
        linex4 (int): 用于存储线跟随模式下的第四条线的X坐标。
        linex5 (int): 用于存储线跟随模式下的第五条线的X坐标。
        uartData (bytearray): 用于存储串口通信的数据。
        qrcode (str): 用于存储识别到的二维码信息。
    """

    def __init__(self, port):
        # 模块连接的端口号
        self.port = port

        # 初始化相关属性
        self.num = 0
        self.angle = 0
        self.x_degress = 0
        self.y_degress = 0
        self.z_degress = 0
        self.centerX = 0
        self.centerY = 0
        self.width = 0
        self.high = 0
        self.linex1 = 0
        self.linex2 = 0
        self.linex3 = 0
        self.linex4 = 0
        self.linex5 = 0

        # 初始化串口数据存储数组
        self.uartData = bytearray(15)
        # 初始化二维码信息为空字符串
        self.qrcode = ''

        # 初始化单总线对象
        self.ow = weonewire(Pin(port))

    def getColorPosition(self, num):
        """
        获取指定颜色的位置信息。

        Args:
            num (int): 颜色编号。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令
        self.writebyte_port(0x05 | num << 5)

        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的5个字节的数据
        for i in range(1, 6):
            self.uartData[i] = self.readbyte_port()
        # 计算中心X坐标
        self.centerX = (self.uartData[0] << 8) | self.uartData[1]
        # 计算中心Y坐标
        self.centerY = (self.uartData[2] << 8) | self.uartData[3]
        # 计算像素数量
        self.pixels = (self.uartData[4] << 8) | self.uartData[5]
        # 如果中心X坐标大于320，则返回0
        if self.centerX > 320:
            return 0
        # 如果中心Y坐标大于240，则返回0
        if self.centerY > 240:
            return 0
        # 延时10毫秒
        time.sleep_ms(10)
        return 1

    def setLabColor(self, num, minL, maxL, minA, maxA, minB, maxB):
        """
        设置指定颜色的Lab颜色空间范围。

        Args:
            num (int): 颜色编号。
            minL (int): L通道的最小值。
            maxL (int): L通道的最大值。
            minA (int): A通道的最小值。
            maxA (int): A通道的最大值。
            minB (int): B通道的最小值。
            maxB (int): B通道的最大值。
        """
        # 颜色编号减1
        num = num - 1
        # 重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 向设备写入命令0x06
        self.writebyte_port(0x06)
        # 再次重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 写入颜色编号
        self.writebyte_port(num)
        # 写入L通道的最小值
        self.writebyte_port(minL)
        # 写入L通道的最大值
        self.writebyte_port(maxL)
        # 写入A通道的最小值
        self.writebyte_port(minA)
        # 写入A通道的最大值
        self.writebyte_port(maxA)
        # 写入B通道的最小值
        self.writebyte_port(minB)
        # 写入B通道的最大值
        self.writebyte_port(maxB)
        # 延时10毫秒
        time.sleep_ms(10)

    def getAppColorPosition(self, num):
        """
        获取指定应用颜色的位置信息。

        Args:
            num (int): 颜色编号。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 颜色编号减1
        num = num - 1
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令
        self.writebyte_port(0x07 | num << 5)
        # 等待设备响应
        self.respond_port()
        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的5个字节的数据
        for i in range(1, 6):
            self.uartData[i] = self.readbyte_port()
        # 计算中心X坐标
        self.centerX = (self.uartData[0] << 8) | self.uartData[1]
        # 计算中心Y坐标
        self.centerY = (self.uartData[2] << 8) | self.uartData[3]
        # 计算像素数量
        self.pixels = (self.uartData[4] << 8) | self.uartData[5]
        # 如果中心X坐标大于320，则返回0
        if self.centerX > 320:
            return 0
        # 如果中心Y坐标大于240，则返回0
        if self.centerY > 240:
            return 0
        # 延时10毫秒
        time.sleep_ms(10)
        return 1

    def setLineFollowerMode(self):
        """
        设置线跟随模式。
        """
        # 重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 向设备写入命令0x08
        self.writebyte_port(0x08)
        # 延时3000毫秒
        time.sleep_ms(3000)

    def setLineFollowerThreshold(self, min_val, max_val):
        """
        设置线跟随模式的阈值。

        Args:
            min_val (int): 最小值。
            max_val (int): 最大值。
        """
        # 重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 向设备写入命令0x0e
        self.writebyte_port(0x0e)
        # 再次重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 写入最小值
        self.writebyte_port(min_val)
        # 写入最大值
        self.writebyte_port(max_val)
        # 延时10毫秒
        time.sleep_ms(10)

    def getLineFollowerAngle(self):
        """
        获取线跟随模式下的角度信息。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x0f
        self.writebyte_port(0x0f)
        # 等待设备响应
        self.respond_port()
        # 读取角度信息并减去90
        self.angle = self.readbyte_port() - 90
        return 1

    def getLineFollowerAxis(self):
        """
        获取线跟随模式下的轴信息。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x09
        self.writebyte_port(0x09)
        # 等待设备响应
        self.respond_port()
        # 读取第一条线的X坐标
        self.linex1 = self.readbyte_port()
        # 如果读取到的第一条线的X坐标为0xff，则返回0
        if self.linex1 == 0xff:
            return 0
        # 读取第二条线的X坐标
        self.linex2 = self.readbyte_port()
        # 读取第三条线的X坐标
        self.linex3 = self.readbyte_port()
        # 读取第四条线的X坐标
        self.linex4 = self.readbyte_port()
        # 读取第五条线的X坐标
        self.linex5 = self.readbyte_port()
        return 1

    def setPixelsThreshold(self, num):
        """
        设置像素阈值。

        Args:
            num (int): 像素阈值。
        """
        # 重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 向设备写入命令0x0a
        self.writebyte_port(0x0a)
        # 再次重置单总线，如果失败则返回
        if self.reset_port() != 0:
            return
        # 写入像素阈值
        self.writebyte_port(num)
        # 延时10毫秒
        time.sleep_ms(10)

    def getColorAllPosition(self, num):
        """
        获取指定颜色的所有位置信息。

        Args:
            num (int): 颜色编号。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 颜色编号减1
        num = num - 1
        # 向设备写入命令
        self.writebyte_port(0x0b | num << 5)
        # 等待设备响应
        self.respond_port()
        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的14个字节的数据
        for i in range(1, 15):
            self.uartData[i] = self.readbyte_port()
        # 计算中心X坐标
        self.centerX = (self.uartData[0] << 8) | self.uartData[1]
        # 计算中心Y坐标
        self.centerY = (self.uartData[2] << 8) | self.uartData[3]
        # 计算像素数量
        self.pixels = (self.uartData[4] << 8) | self.uartData[5]
        # 计算帧的X坐标
        self.frameX = (self.uartData[6] << 8) | self.uartData[7]
        # 计算帧的Y坐标
        self.frameY = (self.uartData[8] << 8) | self.uartData[9]
        # 计算宽度
        self.width = (self.uartData[10] << 8) | self.uartData[11]
        # 计算高度
        self.high = (self.uartData[12] << 8) | self.uartData[13]
        # 计算旋转角度
        self.rotation = self.uartData[14]
        # 计算密度
        self.density = float(self.pixels) / float(self.width * self.high)
        # 延时10毫秒
        time.sleep_ms(10)
        return 1

    def getAppColorAllPosition(self, num):
        """
        获取指定应用颜色的所有位置信息。

        Args:
            num (int): 颜色编号。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 颜色编号减1
        num = num - 1
        # 向设备写入命令
        self.writebyte_port(0x0c | num << 5)
        # 等待设备响应
        self.respond_port()
        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的14个字节的数据
        for i in range(1, 15):
            self.uartData[i] = self.readbyte_port()
        # 计算中心X坐标
        self.centerX = (self.uartData[0] << 8) | self.uartData[1]
        # 计算中心Y坐标
        self.centerY = (self.uartData[2] << 8) | self.uartData[3]
        # 计算像素数量
        self.pixels = (self.uartData[4] << 8) | self.uartData[5]
        # 计算帧的X坐标
        self.frameX = (self.uartData[6] << 8) | self.uartData[7]
        # 计算帧的Y坐标
        self.frameY = (self.uartData[8] << 8) | self.uartData[9]
        # 计算宽度
        self.width = (self.uartData[10] << 8) | self.uartData[11]
        # 计算高度
        self.high = (self.uartData[12] << 8) | self.uartData[13]
        # 计算旋转角度
        self.rotation = self.uartData[14]
        # 计算密度
        self.density = float(self.pixels) / float(self.width * self.high)
        # 延时10毫秒
        time.sleep_ms(10)
        return 1

    def getQrcods(self):
        """
        获取识别到的二维码信息。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 初始化数据存储列表
        data_in = []
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x12
        self.writebyte_port(0x12)
        # 等待设备响应
        self.respond_port()
        # 循环读取20个字节的数据
        for i in range(20):
            data_in.append(self.readbyte_port())
        try:
            # 将读取到的数据转换为UTF-8字符串
            self.qrcode = str(bytes(data_in), 'UTF-8')
        except:
            return 0
        # 如果读取到的二维码信息为空字符串，则返回0
        if self.qrcode == '                    ':
            return 0
        return 1

    def getAprilTag(self):
        """
        获取AprilTag标签的信息。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x13
        self.writebyte_port(0x13)
        # 等待设备响应
        self.respond_port()
        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的11个字节的数据
        for i in range(1, 12):
            self.uartData[i] = self.readbyte_port()
        # 计算编号
        self.num = (self.uartData[0] << 8) | self.uartData[1]
        # 计算X轴的角度
        self.x_degress = (self.uartData[2] << 8) | self.uartData[3]
        # 计算Y轴的角度
        self.y_degress = (self.uartData[4] << 8) | self.uartData[5]
        # 计算Z轴的角度
        self.z_degress = (self.uartData[6] << 8) | self.uartData[7]
        # 计算中心X坐标
        self.centerX = self.uartData[8]
        # 计算中心Y坐标
        self.centerY = self.uartData[9]
        # 计算宽度
        self.width = self.uartData[10]
        # 计算高度
        self.high = self.uartData[11]
        return 1

    def getAprilTagAt(self, index=0):
        """
        获取指定索引的AprilTag标签的信息。

        Args:
            index (int): 标签的索引，默认为0。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x17
        self.writebyte_port(0x17)
        # 再次重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 写入索引的高8位
        self.writebyte_port(index >> 8)
        # 写入索引的低8位
        self.writebyte_port(index)
        # 等待设备响应
        self.respond_port()
        # 读取第一个字节的数据
        self.uartData[0] = self.readbyte_port()
        # 如果读取到的第一个字节为0xff，则返回0
        if self.uartData[0] == 0xff:
            return 0
        # 循环读取接下来的11个字节的数据
        for i in range(1, 12):
            self.uartData[i] = self.readbyte_port()
        # 计算编号
        self.num = (self.uartData[0] << 8) | self.uartData[1]
        # 计算X轴的角度
        self.x_degress = (self.uartData[2] << 8) | self.uartData[3]
        # 计算Y轴的角度
        self.y_degress = (self.uartData[4] << 8) | self.uartData[5]
        # 计算Z轴的角度
        self.z_degress = (self.uartData[6] << 8) | self.uartData[7]
        # 计算中心X坐标
        self.centerX = self.uartData[8]
        # 计算中心Y坐标
        self.centerY = self.uartData[9]
        # 计算宽度
        self.width = self.uartData[10]
        # 计算高度
        self.high = self.uartData[11]
        return 1

    def setLedBrightness(self, v):
        """
        设置LED的亮度。

        Args:
            v (int): 亮度值。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x14
        self.writebyte_port(0x14)
        # 再次重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 写入亮度值
        self.writebyte_port(v)

    def get20Classes(self):
        """
        获取20分类的识别结果。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x15
        self.writebyte_port(0x15)
        # 等待设备响应
        self.respond_port()
        # 读取识别结果的编号
        self.num = self.readbyte_port()
        # 如果编号为0或者大于20，则返回0
        if (self.num == 0) or (self.num > 20):
            return 0
        return 1

    def getTrafficClasses(self):
        """
        获取交通分类的识别结果。

        Returns:
            int: 成功返回1，失败返回0。
        """
        # 重置单总线，如果失败则返回0
        if self.reset_port() != 0:
            return 0
        # 向设备写入命令0x16
        self.writebyte_port(0x16)
        # 等待设备响应
        self.respond_port()
        # 读取识别结果的编号
        self.num = self.readbyte_port()
        # 如果编号为0或者大于6，则返回0
        if (self.num == 0) or (self.num > 6):
            return 0
        return 1

    def reset_port(self):
        """
        重置单总线。

        Returns:
            int: 重置结果。
        """
        # 潜在问题：每次调用都会重新创建weonewire对象，可优化为使用已初始化的self.ow
        return self.ow.reset()

    def writebyte_port(self, byte):
        """
        向单总线写入一个字节的数据。

        Args:
            byte (int): 要写入的字节数据。
        """
        # 潜在问题：每次调用都会重新创建weonewire对象，可优化为使用已初始化的self.ow
        self.ow.writebyte(byte)

    def readbyte_port(self):
        """
        从单总线读取一个字节的数据。

        Returns:
            int: 读取到的字节数据。
        """
        # 潜在问题：每次调用都会重新创建weonewire对象，可优化为使用已初始化的self.ow
        return self.ow.readbyte()

    def respond_port(self):
        """
        等待设备响应。
        """
        # 潜在问题：每次调用都会重新创建weonewire对象，可优化为使用已初始化的self.ow
        self.ow.respond()
