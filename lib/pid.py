class PID:
    """
    PID 控制器
    用于根据目标值和实际值的偏差计算控制输出

    参数:
        kp - 比例系数,越大响应越快但可能震荡
        ki - 积分系数,消除稳态误差
        kd - 微分系数,抑制超调,提高响应速度
    """
    def __init__(self, kp=0, ki=0, kd=0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.prev_error = 0
        self.integral = 0

    def compute(self, setpoint, input_val, dt=0.01):
        """
        计算 PID 输出

        参数:
            setpoint  - 目标值
            input_val - 实际测量值
            dt        - 控制周期(秒),默认0.01

        返回:
            PID 控制输出值
        """
        error = setpoint - input_val
        self.integral += error * dt
        self.integral = max(-100, min(100, self.integral))
        derivative = (error - self.prev_error) / dt if dt > 0 else 0
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        self.prev_error = error
        return output

    def reset(self):
        """重置积分项和上次误差"""
        self.prev_error = 0
        self.integral = 0