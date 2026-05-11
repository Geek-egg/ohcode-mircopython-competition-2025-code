from machine import I2C
from openbrother_py import tac9548a
import time
i2c = I2C(1)
tac = tac9548a(i2c)
motor_num = {"m1": 49, "m2": 50, "m3": 51, "m4": 52}
class PIDController:
    def __init__(self, KP, KI, KD,max_integral=100):
        self.KP = KP
        self.KI = KI
        self.KD = KD
        self.last_error = 0
        self.integral = 0
        self.max_integral = max_integral  # 积分抗饱和限制
        self.last_time = time.ticks_ms()
        self.SENSOR_MIN = 0
        self.SENSOR_MAX = 4000
    def compute(self, error, dt):
        self.integral = max(min(self.integral + error * dt, self.max_integral), -self.max_integral)
        derivative = (error - self.last_error) / dt if dt > 0.001 else 0
        self.last_error = error
        return self.KP * error + self.KI * self.integral + self.KD * derivative
    def pid_correction(self,sensor1,sensor2):
        error = (sensor1 - sensor2) / (self.SENSOR_MAX - self.SENSOR_MIN)
        now = time.ticks_ms()
        dt = time.ticks_diff(now, self.last_time) / 1000.0
        self.last_time = now
        adj = self.compute(error, dt)
        time.sleep_ms(20)
        return adj
def map_range(x, x1=4, x2=7, a=7, b=4):
    return a + (x - x1) * (b - a) / (x2 - x1)
five_line_sensor= 0
five_line_sensor_value = [0,0,0,0,0]
def set_five_line_pin(num):
    global five_line_sensor
    five_line_sensor = num
def get_five_line_sensor_value(num):
    global five_line_sensor_value
    sensor_num = {'l1': 0, 'l2': 1, 'l3': 2, 'l4': 3, 'l5': 4}
    return five_line_sensor_value[sensor_num[num]]
def read_fivelinesensors(*args):
    global five_line_sensor,five_line_sensor_value
    num = five_line_sensor
    sensor_num = {'l1':0,'l2':1,'l3':2,'l4':3,'l5':4}
    if num >= 4:
        num = map_range(num)
    tac.set_channel(num)
    i2c.writeto(0x36, bytes([65, 65]))
    data = i2c.readfrom(0x36, 10)
    five_line_sensor_value = [int.from_bytes(data[i:i + 2], 'little') for i in range(0, 10, 2)]
    if args:
        return five_line_sensor_value[sensor_num[args[0]]]
    else:
        return five_line_sensor_value
def ultrasonic_get_dis(num):
    if num >= 4:
        num = map_range(num)
    tac.set_channel(num)
    value = i2c.readfrom(0x61, 2)
    value_cm = (value[0] << 8 | value[1]) * 0.1
    if value_cm == 0:
        time.sleep_ms(500)
        value = i2c.readfrom(0x61, 2)
        value_cm = (value[0] << 8 | value[1]) * 0.1
    return (value_cm - 0.5)*10
       

def linear_mapping(x, new_range =  (120, 255)):
    old_min, old_max = (1,100)
    new_min, new_max = new_range
    return round(new_min + (x - old_min) * (new_max - new_min) / (old_max - old_min))
def start_motor(side, speed,dd):
    global motor_num
    direction = 45 if dd == 0 else 43
    if speed == 0:
        abs_speed = 0
    elif abs(speed) > 100:
        abs_speed = 255
    else:
        abs_speed = linear_mapping(abs(speed))
    cmd = bytes([67, motor_num[side], 77, 49, direction, abs_speed])
    i2c.writeto(0x39, cmd)
def start_motor_for(side, speed):
    global motor_num
    direction = 45 if speed >= 0 else 43
    if speed == 0:
        abs_speed = 0
    elif abs(speed) > 100:
        abs_speed = 255
    else:
        abs_speed = linear_mapping(abs(speed))
    cmd = bytes([67, motor_num[side], 77, 49, direction, abs_speed])
    i2c.writeto(0x39, cmd)
def stop_motor(*motor):
    global motor_num
    if motor:
        if motor[0] != 'all' and len(motor) == 1:
            cmd = bytes([67, motor_num[motor[0]], 77, 49, 45, 0])
            i2c.writeto(0x39, cmd)
        elif motor[0] == 'all' and len(motor) == 1:
            for i in motor_num.values():
                cmd = bytes([67, i, 77, 49, 45, 0])
                i2c.writeto(0x39, cmd)
        else:
            for i in motor_num:
                cmd = bytes([67, motor_num[i], 77, 49, 45, 0])
                i2c.writeto(0x39, cmd)
five_line_sensor_most_valuable = [0,0]
def sensor_calibration():
    global five_line_sensor_most_valuable
    max_val = min_val = read_fivelinesensors()[1]
    for _ in range(100):
        line_num = read_fivelinesensors()
        max_val = max(max_val, max(line_num))
        min_val = min(min_val, min(line_num))
        time.sleep_ms(20)
    five_line_sensor_most_valuable = [min_val, max_val]
    return None
def get_most_valuable(num):
    global five_line_sensor_most_valuable
    return five_line_sensor_most_valuable[num]
def read_laus(num):
    i2c.writeto(0x39, bytes([78, motor_num[num]]))
    data = i2c.readfrom(0x39, 4)
    n_data = int.from_bytes(data, 'little')
    if n_data & 0x80000000:
        n_data = n_data - (1 << 32)
    return n_data*-1
def clear_laus(*num):
    if num[0] == 'all':
        i2c.writeto(0x39, bytes([78, 67, 67]))
    else:
        i2c.writeto(0x39, bytes([78, 67, motor_num[num[0]]]))
def forward_by_time(left_motor,right_motor,run_time, speed,dd):
    last_time = time.ticks_ms() + run_time
    while time.ticks_ms() - last_time < 0:
        start_motor(left_motor, speed,dd)
        start_motor(right_motor, speed,dd)
    stop_motor(left_motor,right_motor)
def servo_angle_(num, angle,max_angle = 360):
    senvo_num = {'s1': 49, 's2': 50, 's3': 51, 's4': 52}
    i2c.writeto(0x39, bytes([83, senvo_num[num], int(max_angle / 90 - 2), angle >> 8, angle % 256]))















