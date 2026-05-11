import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeMP3:
    """
    用于控制OpenBrother的WeMP3模块的类。

    Attributes:
        port (int): WeMP3模块的端口号。
        ow (weonewire): WeMP3模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化MP3类。

        Args:
            port (int): WeMP3模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def appointDevice(self, value):
        """
        指定设备。

        Args:
            value: 要指定的设备值。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入命令0x07
        self.ow.writebyte(0x07)
        # 再次调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入指定的设备值
        self.ow.writebyte(value)
        # 延时150毫秒
        time.sleep_ms(150)

    def appointVolume(self, value):
        """
        指定音量。

        Args:
            value: 要指定的音量值。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入命令0x03
        self.ow.writebyte(0x03)
        # 再次调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入指定的音量值
        self.ow.writebyte(value)
        # 延时50毫秒
        time.sleep_ms(50)

    def appointMusic(self, value):
        """
        指定音乐。

        Args:
            value: 要指定的音乐值。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入命令0x02
        self.ow.writebyte(0x02)
        # 再次调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入音乐值的高8位
        self.ow.writebyte(value >> 8)
        # 调用weonewire对象的writebyte方法写入音乐值
        self.ow.writebyte(value)
        # 延时50毫秒
        time.sleep_ms(50)

    def play(self):
        """
        播放音乐。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入播放命令0x06
        self.ow.writebyte(0x06)
        # 延时50毫秒
        time.sleep_ms(50)

    def pause(self):
        """
        暂停音乐。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入暂停命令0x05
        self.ow.writebyte(0x05)
        # 延时50毫秒
        time.sleep_ms(50)

    def prevMusic(self):
        """
        播放上一首音乐。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入播放上一首命令0x09
        self.ow.writebyte(0x09)
        # 延时50毫秒
        time.sleep_ms(50)

    def nextMusic(self):
        """
        播放下一首音乐。

        Returns:
            int: 如果复位失败返回0，否则继续执行后续操作。
        """
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 0
        # 调用weonewire对象的writebyte方法写入播放下一首命令0x04
        self.ow.writebyte(0x04)
        # 延时50毫秒
        time.sleep_ms(50)

    def isOver(self):
        """
        检查音乐是否播放结束。

        Returns:
            int: 如果复位失败返回2，否则返回读取的值。
        """
        value = 0
        # 调用weonewire对象的reset方法进行复位操作
        if self.ow.reset() != 0:
            return 2
        # 调用weonewire对象的writebyte方法写入检查命令0x08
        self.ow.writebyte(0x08)
        # 调用weonewire对象的respond方法等待响应
        self.ow.respond()
        # 调用weonewire对象的readbyte方法读取值
        value = self.ow.readbyte()
        # 延时500微秒
        time.sleep_us(500)
        return value