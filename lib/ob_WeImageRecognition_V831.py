import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeImageRecognition_V831:
    """
    用于控制OpenBrother的WeImageRecognition模块的类。

    Attributes:
        port (int): WeImageRecognition模块的端口号。
        ow (weonewire): WeImageRecognition模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化图像识别类。

        Args:
            port (int): WeImageRecognition模块的端口号。
        """
        self.port = port
        self.ow = weonewire(Pin(port))

        # 初始化标志位和数据存储变量
        self.set_flag = 0
        self.uartData = bytearray(40)
        self.face_num = 0
        self.centerX = 0
        self.centerY = 0
        self.high = 0
        self.width = 0
        self.id = -1
        self.prob = 0
        self.face_mask = 0
        self.angle = 0
        self.lightness = 0
        self.license_plate = ""
        self.qr_code = ""
        self.bar_code = ""
        self.pixels = 0
        self.ball_color_index = 0
        self.colorball_pixels_threshold = 0
        self.colorball_area_threshold = 0
        self.custom_color_index = 0
        self.customcolor_pixels_threshold = 0
        self.customcolor_area_threshold = 0
        self.lightness = -1
        self.number_index = -1
        self.apriltag_index = -1

    def faceDetection(self):
        """
        进行人脸检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 1:
            self.set_flag = 1
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x00)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(20)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.face_num = self.uartData[0]
        self.centerX = self.uartData[1]
        self.centerY = self.uartData[2]
        self.high = self.uartData[3]
        self.width = self.uartData[4]
        return 1

    def faceRecognition(self):
        """
        进行人脸识别。

        Returns:
            int: 若识别成功返回1，否则返回0。
        """
        if self.set_flag != 2:
            self.set_flag = 2
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x00)
            self.ow.writebyte(0x01)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(20)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        return 1

    def maskDetection(self):
        """
        进行口罩检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 3:
            self.set_flag = 3
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x00)
            self.ow.writebyte(0x02)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(20)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.face_mask = self.uartData[0]
        return 1

    def simpleGesture(self):
        """
        进行简单手势检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 4:
            self.set_flag = 4
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x01)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(30)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        self.centerX = self.uartData[2]
        self.centerY = self.uartData[3]
        self.high = self.uartData[4]
        self.width = self.uartData[5]
        return 1

    def moraGesture(self):
        """
        进行猜拳手势检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 5:
            self.set_flag = 5
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x01)
            self.ow.writebyte(0x01)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(30)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        self.centerX = self.uartData[2]
        self.centerY = self.uartData[3]
        self.high = self.uartData[4]
        self.width = self.uartData[5]
        return 1

    def getColorBall(self, index, pixels_threshold, area_threshold):
        """
        获取指定颜色球的信息。

        Args:
            index (int): 颜色球的索引。
            pixels_threshold (int): 像素阈值。
            area_threshold (int): 面积阈值。

        Returns:
            int: 若获取成功返回1，否则返回0。
        """
        if self.set_flag != 6:
            self.set_flag = 6
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x02)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(40)

        if self.ball_color_index != index:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(index)
            self.ball_color_index = index

        if self.colorball_pixels_threshold != pixels_threshold:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x06)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(pixels_threshold >> 8)
            self.ow.writebyte(pixels_threshold)
            self.colorball_pixels_threshold = pixels_threshold

        if self.colorball_area_threshold != area_threshold:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x07)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(area_threshold >> 8)
            self.ow.writebyte(area_threshold)
            self.colorball_area_threshold = area_threshold
        time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.pixels = (self.uartData[1] << 8) | self.uartData[2]
        self.centerX = self.uartData[3]
        self.centerY = self.uartData[4]
        self.high = self.uartData[5]
        self.width = self.uartData[6]
        return 1

    def getCustomColor(self, index, pixels_threshold, area_threshold):
        """
        获取指定自定义颜色的信息。

        Args:
            index (int): 自定义颜色的索引。
            pixels_threshold (int): 像素阈值。
            area_threshold (int): 面积阈值。

        Returns:
            int: 若获取成功返回1，否则返回0。
        """
        if self.set_flag != 7:
            self.set_flag = 7
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x02)
            self.ow.writebyte(0x01)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(40)

        if self.custom_color_index != index:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(index)
            self.custom_color_index = index

        if self.customcolor_pixels_threshold != pixels_threshold:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x06)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(pixels_threshold >> 8)
            self.ow.writebyte(pixels_threshold)
            self.customcolor_pixels_threshold = pixels_threshold

        if self.customcolor_area_threshold != area_threshold:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x07)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(area_threshold >> 8)
            self.ow.writebyte(area_threshold)
            self.customcolor_area_threshold = area_threshold
        time.sleep_ms(15)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.pixels = (self.uartData[1] << 8) | self.uartData[2]
        self.centerX = self.uartData[3]
        self.centerY = self.uartData[4]
        self.high = self.uartData[5]
        self.width = self.uartData[6]
        return 1

    def numberDetection(self, index):
        """
        进行数字检测。

        Args:
            index (int): 数字的索引。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 8:
            self.set_flag = 8
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(30)

        if self.number_index != index:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(index)
            self.number_index = index
        time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0] - 0x30
        self.prob = self.uartData[1]
        self.centerX = self.uartData[2]
        self.centerY = self.uartData[3]
        self.high = self.uartData[4]
        self.width = self.uartData[5]
        return 1

    def licensePlateDetection(self):
        """
        进行车牌检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 9:
            self.set_flag = 9
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            self.ow.writebyte(0x01)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(40)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.license_plate = ''.join(chr(byte) for byte in self.uartData[:data_len])
        return 1

    def getQRCode(self):
        """
        获取二维码信息。

        Returns:
            int: 若获取成功返回1，否则返回0。
        """
        if self.set_flag != 10:
            self.set_flag = 10
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(60)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.qr_code = ''.join(chr(byte) for byte in self.uartData[:data_len])
        return 1

    def getApriltag(self, index):
        """
        获取AprilTag信息。

        Args:
            index (int): AprilTag的索引。

        Returns:
            int: 若获取成功返回1，否则返回0。
        """
        if self.set_flag != 11:
            self.set_flag = 11
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            self.ow.writebyte(0x01)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(50)

        if self.apriltag_index != index:
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(index)
            self.apriltag_index = index
        time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.centerX = self.uartData[1]
        self.centerY = self.uartData[2]
        self.high = self.uartData[3]
        self.width = self.uartData[4]
        self.x_rotation = (self.uartData[5] << 8) | self.uartData[6]
        self.y_rotation = (self.uartData[7] << 8) | self.uartData[8]
        self.z_rotation = (self.uartData[9] << 8) | self.uartData[10]
        return 1

    def getBarCode(self):
        """
        获取条形码信息。

        Returns:
            int: 若获取成功返回1，否则返回0。
        """
        if self.set_flag != 12:
            self.set_flag = 12
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x04)
            self.ow.writebyte(0x02)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(40)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.bar_code = ''.join(chr(byte) for byte in self.uartData[:data_len])
        return 1

    def trafficCardDetection(self):
        """
        进行交通卡检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 13:
            self.set_flag = 13
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(30)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        self.centerX = self.uartData[2]
        self.centerY = self.uartData[3]
        self.high = self.uartData[4]
        self.width = self.uartData[5]
        return 1

    def objects20Detection(self):
        """
        进行20种物体检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 14:
            self.set_flag = 14
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x06)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(30)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        self.centerX = self.uartData[2]
        self.centerY = self.uartData[3]
        self.high = self.uartData[4]
        self.width = self.uartData[5]
        return 1

    def visionFollower(self):
        """
        进行视觉跟随检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 15:
            self.set_flag = 15
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x07)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(20)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.angle = self.uartData[0] - 100
        return 1

    def selfLearnClasses(self):
        """
        进行自学习类别检测。

        Returns:
            int: 若检测成功返回1，否则返回0。
        """
        if self.set_flag != 16:
            self.set_flag = 16
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x03)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x08)
            self.ow.writebyte(0x00)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(0x05)
            if self.ow.reset() != 0:
                return 0
            self.ow.writebyte(20)
            time.sleep_ms(10)

        if self.ow.reset() != 0:
            return 0
        self.ow.writebyte(0x02)
        self.ow.respond()
        data_len = self.ow.readbyte()
        if data_len == 0:
            return 0
        for i in range(data_len):
            self.uartData[i] = self.ow.readbyte()
        self.id = self.uartData[0]
        self.prob = self.uartData[1]
        return 1

    def setLightness(self, value):
        """
        设置亮度。

        Args:
            value (int): 亮度值。
        """
        if self.lightness != value:
            self.lightness = value
            if self.ow.reset() != 0:
                return
            self.ow.writebyte(0x20)
            if self.ow.reset() != 0:
                return
            self.ow.writebyte(self.lightness)
            time.sleep_ms(5)