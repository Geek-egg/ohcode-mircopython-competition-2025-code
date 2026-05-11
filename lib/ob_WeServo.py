import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)
from machine import PWM, Pin

class WeServo:
    """
    控制舵机的类，提供了设置舵机脉冲宽度和角度的方法。

    Attributes:
        port (int): 舵机连接的引脚端口号。
        min_us (int): 舵机最小脉冲宽度，单位为微秒，默认为500。
        max_us (int): 舵机最大脉冲宽度，单位为微秒，默认为2500。
        actuation_range (int): 舵机的活动角度范围，默认为180度。
        pwm (PWM): 用于控制舵机的PWM对象。
    """
    def __init__(self, port, min_us=500, max_us=2500, actuation_range=180):
        """
        初始化WeServo类的实例。

        Args:
            port (int): 舵机连接的引脚端口号。
            min_us (int, optional): 舵机最小脉冲宽度，单位为微秒，默认为500。
            max_us (int, optional): 舵机最大脉冲宽度，单位为微秒，默认为2500。
            actuation_range (int, optional): 舵机的活动角度范围，默认为180度。
        """
        self.port = port
        self.min_us = min_us
        self.max_us = max_us
        self.actuation_range = actuation_range
        # 初始化PWM对象，设置初始占空比为0，频率为50Hz
        self.pwm = PWM(Pin(self.port), duty = 0, freq = 50)

    def write_us(self, us):
        """
        根据输入的脉冲宽度设置舵机位置。

        Args:
            us (int): 要设置的脉冲宽度，单位为微秒。

        Raises:
            ValueError: 如果输入的脉冲宽度超出了最小或最大范围。
        """
        if us < self.min_us or us > self.max_us:
            raise ValueError("us out of range")
        # 计算占空比，将脉冲宽度转换为0-1023的占空比数值
        duty = round(us / 20000 * 1023)
        # 设置PWM的占空比
        self.pwm.duty(duty)

    def write_angle(self, angle):
        """
        根据输入的角度设置舵机位置。

        Args:
            angle (int): 要设置的角度，单位为度。

        Raises:
            ValueError: 如果输入的角度超出了活动角度范围。
        """
        if angle < 0 or angle > self.actuation_range:
            raise ValueError("Angle out of range")
        # 计算脉冲宽度范围
        us_range = self.max_us - self.min_us
        # 根据角度计算对应的脉冲宽度
        us = self.min_us + round(angle * us_range / self.actuation_range)
        # 调用write_us方法设置脉冲宽度
        self.write_us(us)
        