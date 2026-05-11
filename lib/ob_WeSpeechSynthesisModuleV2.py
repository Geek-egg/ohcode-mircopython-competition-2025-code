import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)
from openbrother import SoftUART
from machine import Pin, UART
import time

from Utilities.utf2gb2312 import *

class ob_WeSpeechSynthesisModuleV2:
    """
    该类用于初始化和控制 ob_WeSpeechSynthesisModuleV2 语音合成模块。
    """

    def __init__(self, port):
        """
        初始化 ob_WeSpeechSynthesisModuleV2 类。

        Args:
            port (int): 模块连接的端口号。
        """
        self.port = port
        # Bug 修复：将 Null 改为 None，因为 Python 中表示空对象使用 None
        self.speech_serial = SoftUART(tx=Pin(self.port), rx=None)

    def begin_speak(self, length):
        """
        发送开始语音合成的指令。

        Args:
            length (int): 要合成语音的数据长度。
        """
        # 发送开始语音合成的指令，指令格式为 [0xFD, 长度高字节, 长度低字节, 0x01, 0x01]
        self.speech_serial.write(bytes([0xFD, (length + 2) >> 8 & 0xFF, (length + 2) & 0xFF, 0x01, 0x01]))

    def speak(self, data_in):
        """
        进行语音合成。

        Args:
            data_in (str): 要合成语音的文本数据。
        """
        # 将输入的文本数据转换为特定的字节格式
        data_in = fontbyte.strs(data_in)
        # 发送开始语音合成的指令
        self.begin_speak(len(data_in))
        # 发送要合成语音的数据
        self.speech_serial.write(data_in)


