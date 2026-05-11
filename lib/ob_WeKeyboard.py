import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin


class ob_WeKeyboard:
    """
    用于控制OpenBrother的WeKeyboard模块的类。

    Attributes:
        port (int): WeKeyboard模块的端口号。
        ow (weonewire): WeKeyboard模块的weonewire对象。
    """

    def __init__(self, port):
        """
        初始化键盘类。

        Args:
            port (int): WeKeyboard模块的端口号。
        """
        self.port = port
        # 使用传入的端口号初始化weonewire对象
        self.ow = weonewire(Pin(port))

    def read(self):
        """
        读取键盘输入。

        若在5秒内已经更新过数据，则不进行更新。

        Returns:
            int: 读取到的键盘输入值。
        """
        # 修正：使用self.ow.reset()
        if self.ow.reset()!= 0:
            return 0
        # 修正：使用self.ow.writebyte()
        self.ow.writebyte(0x02)
        # 修正：使用self.ow.respond()
        self.ow.respond()
        # 修正：使用self.ow.readbyte()
        return self.ow.readbyte()
    
    