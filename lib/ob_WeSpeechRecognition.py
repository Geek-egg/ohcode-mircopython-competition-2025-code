import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time


class ob_WeSpeechRecognition:
    """
    ob_pro_SpeechRecognition类用于与语音识别设备进行交互。

    Attributes:
        port (int): 设备连接的端口号。
        ow (weonewire.OneWire): OneWire总线对象，用于与设备通信。
    """
    def __init__(self, port):
        """
        初始化ob_pro_SpeechRecognition类的实例。

        Args:
            port (int): 设备连接的端口号。
        """
        self.port = port
        # 初始化OneWire总线对象，使用指定端口的引脚
        self.ow = weonewire(Pin(port))
        
    def setKeyword(self, cmd_str):
        """
        设置语音识别的关键词。

        Args:
            cmd_str (str): 要设置的关键词字符串。
        """
        # 重置总线，如果重置失败则返回
        if self.ow.reset(self.port): 
            return
        # 向设备写入命令码0x02
        self.ow.writebyte(0x02)
        # 再次重置总线，如果重置失败则返回
        if self.ow.reset(self.port):
            return
        # 向设备写入命令码0x00
        self.ow.writebyte(0x00)
        
        # 遍历关键词字符串，逐个字符写入设备
        for i in range(0, len(cmd_str)):
            # 获取字符的ASCII码
            v = ord(cmd_str[i])
            if v == 0:
                break
            # 向设备写入字符的ASCII码
            self.ow.writebyte(self.port, v)
        # 写入结束符0x00
        self.ow.writebyte(self.port, 0x00)
        # 等待10毫秒
        time.sleep_ms(10)
        
    def setPassword(self, cmd_list, cmd_str):
        """
        设置语音识别的密码。

        Args:
            cmd_list (int): 命令列表的代码。
            cmd_str (str): 要设置的密码字符串。
        """
        # 重置总线，如果重置失败则返回
        if self.ow.reset(self.port): 
            return
        # 向设备写入命令码0x02
        self.ow.writebyte(0x02)
        # 再次重置总线，如果重置失败则返回
        if self.ow.reset(self.port): 
            return
        # 向设备写入命令列表的代码
        self.ow.writebyte(cmd_list)
        # 遍历密码字符串，逐个字符写入设备
        for i in range(0,len(cmd_str)):
            # 获取字符的ASCII码
            v = ord(cmd_str[i])
            if v==0:
                break
            # 向设备写入字符的ASCII码
            self.ow.writebyte(self.port,v)
        # 写入结束符0x00
        self.ow.writebyte(self.port,0x00)
        # 等待10毫秒
        time.sleep_ms(10)
    
    def read(self):
        """
        从语音识别设备读取数据。

        Returns:
            int: 读取到的数据值，如果读取失败则返回0。
        """
        value = 0
        # 重置总线，如果重置失败则返回0
        if self.ow.reset(self.port)!=0:return 0
        # 向设备写入命令码0x03
        self.ow.writebyte(self.port,0x03)
        # 等待设备响应
        self.ow.respond(self.port)
        # 从设备读取一个字节的数据
        value = self.ow.readbyte(self.port)
        # 等待50毫秒
        time.sleep_ms(50)
        return value
    
    def setTriggerMode(self, mode):
        """
        设置语音识别设备的触发模式。

        Args:
            mode (int): 要设置的触发模式代码。
        """
        # 重置总线，如果重置失败则返回
        if self.ow.reset(self.port)!=0:return
        # 向设备写入命令码0x04
        self.ow.writebyte(self.port,0x04)
        # 再次重置总线，如果重置失败则返回
        if self.ow.reset(self.port)!=0:return
        # 向设备写入触发模式代码减1
        self.ow.writebyte(self.port,mode-1)
        # 等待10毫秒
        time.sleep_ms(10)