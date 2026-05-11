import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeInfrareReceiver:
    """
    用于控制OpenBrother的WeInfrareReceiver模块的类。

    Attributes:
        port (int): WeInfrareReceiver模块的端口号。
        recv (Pin): 用于接收红外信号的引脚对象。
        IR_CODE (int): 存储接收到的红外代码。
        time_us (int): 记录时间间隔，单位为微秒。
        New_IR_CODE_Flag (int): 新红外代码标志，用于指示是否接收到新的红外代码。
        Repeat_Flag (int): 重复标志，用于指示是否接收到重复的红外信号。
        cn (int): 计数器，用于记录脉冲数量。
        IR_CMD (int): 存储当前的红外命令。
        last_time (int): 记录上一次的时间，用于计算时间间隔。
        IR_CONTROLLER_* (int): 定义不同红外遥控器按键对应的代码。
    """

    def __init__(self, port):
        """
        初始化红外接收器类。

        Args:
            port (int): WeInfrareReceiver模块的端口号。
        """
        # 初始化接收引脚，设置为输入模式
        self.recv = Pin(port, Pin.IN)
        # 为引脚的下降沿中断设置处理函数
        self.recv.irq(trigger=Pin.IRQ_FALLING, handler=self._decodeNEC)
        # 初始化红外代码
        self.IR_CODE = 0x00000000
        # 初始化时间间隔
        self.time_us = 0x0000
        # 初始化新红外代码标志
        self.New_IR_CODE_Flag = 0
        # 初始化重复标志
        self.Repeat_Flag = 0
        # 初始化计数器
        self.cn = 0
        # 初始化红外命令
        self.IR_CMD = 0x00
        # 初始化上一次时间
        self.last_time = 0

        # 定义不同红外遥控器按键对应的代码
        self.IR_CONTROLLER_A = 0x45
        self.IR_CONTROLLER_B = 0x46
        self.IR_CONTROLLER_C = 0x47
        self.IR_CONTROLLER_D = 0x44
        self.IR_CONTROLLER_UP = 0x40
        self.IR_CONTROLLER_E = 0x43
        self.IR_CONTROLLER_LEFT = 0x07
        self.IR_CONTROLLER_OK = 0x15
        self.IR_CONTROLLER_RIGHT = 0x09
        self.IR_CONTROLLER_DOWN = 0x19
        self.IR_CONTROLLER_F = 0x0D
        self.IR_CONTROLLER_0 = 0x16
        self.IR_CONTROLLER_1 = 0x0C
        self.IR_CONTROLLER_2 = 0x18
        self.IR_CONTROLLER_3 = 0x5E
        self.IR_CONTROLLER_4 = 0x08
        self.IR_CONTROLLER_5 = 0x1C
        self.IR_CONTROLLER_6 = 0x5A
        self.IR_CONTROLLER_7 = 0x42
        self.IR_CONTROLLER_8 = 0x52
        self.IR_CONTROLLER_9 = 0x4A

    def begin(self):
        """
        开始接收红外信号，重新设置引脚的下降沿中断处理函数。
        """
        self.recv.irq(trigger=Pin.IRQ_FALLING, handler=self._decodeNEC)

    def _decodeNEC(self, source):
        """
        解码NEC协议的红外信号。

        Args:
            source: 中断源，通常为引脚对象。
        """
        # 获取当前时间，单位为微秒
        current_time = time.ticks_us()
        # 计算时间间隔
        self.time_us = time.ticks_diff(current_time, self.last_time)
        # 更新上一次时间
        self.last_time = current_time
        # print(self.time_us)  #debug

        # 判断是否为引导码
        if 13300 < self.time_us < 13600:
            # 重置计数器
            self.cn = 1
            # 重置红外代码
            self.IR_CODE = 0x00000000
        # 判断是否为重复码
        elif 11000 < self.time_us <= 11500:
            # 重置计数器
            self.cn = 1
            # 设置重复标志
            self.Repeat_Flag = 1

        # 处理34个脉冲以内的情况
        if self.cn < 34:
            # 判断是否为逻辑0
            if 1000 < self.time_us < 1300:
                # 逻辑0处理，不改变IR_CODE的值
                self.IR_CODE = self.IR_CODE | 0x00000000
                if self.cn < 33:
                    # 右移一位
                    self.IR_CODE = self.IR_CODE >> 1
            # 判断是否为逻辑1
            elif 2000 < self.time_us < 2450:
                # 逻辑1处理，设置最高位为1
                self.IR_CODE = self.IR_CODE | 0x80000000
                if self.cn < 33:
                    # 右移一位
                    self.IR_CODE = self.IR_CODE >> 1

        # 计数器加1
        self.cn = self.cn + 1

        # 判断是否接收到完整的34个脉冲
        if self.cn == 34:
            # 重置计数器
            self.cn = 0
            # 设置新红外代码标志
            self.New_IR_CODE_Flag = 1

    def loop(self):
        """
        主循环函数，处理红外信号的接收和处理。
        """
        # 重置红外命令
        self.IR_CMD = 0x00
        # 初始化时间戳
        timestamp = 0
        # 判断是否接收到新的红外代码或重复代码
        if self.Repeat_Flag == 1 or self.New_IR_CODE_Flag == 1:
            # 获取当前时间，单位为毫秒
            timestamp = time.ticks_ms()
            # 提取红外命令
            self.IR_CMD = self.IR_CODE >> 16 & 0xff
            # 重置新红外代码标志
            self.New_IR_CODE_Flag = 0
            # 重置重复标志
            self.Repeat_Flag = 0
        # 判断是否超时
        elif time.ticks_ms() - timestamp > 20:
            # 重置红外命令
            self.IR_CMD = 0x00
        # 延时110毫秒
        time.sleep_ms(110)

    def isKeyPressed(self, ir_key):
        """
        判断指定的红外按键是否被按下。

        Args:
            ir_key (int): 要判断的红外按键代码。

        Returns:
            bool: 如果按键被按下返回True，否则返回False。
        """
        # 判断红外命令是否有效且与指定按键代码匹配
        if self.IR_CMD > 0 and ir_key == self.IR_CMD:
            return True
        else:
            return False