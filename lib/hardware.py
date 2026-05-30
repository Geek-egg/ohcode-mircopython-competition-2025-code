from machine import I2C
import ustruct
import time
from ohcode import adc

i2c = I2C(1)
i2c.writeto(16, bytes([255, 255]))


adc1 = adc(1)
adc2 = adc(2)
adc13 = adc(13)
adc14 = adc(14)
sensors = [adc14, adc1, adc2, adc13]

def getgray():
    gray = [0, 0, 0, 0]
    for i in range(4):
        gray[i] = sensors[i].read_analog()
    return gray



def motor_forward(motor_id, speed=50, duration=0):
    print(f"motor {motor_id} forward {speed}")
    spd_bytes = ustruct.pack("<f", speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

def motor_backward(motor_id, speed=50, duration=0):
    print(f"motor {motor_id} backward {speed}")
    spd_bytes = ustruct.pack("<f", -speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

def motor_stop(motor_id):
    print(f"motor {motor_id} stop")
    stop_bytes = ustruct.pack("<f", 0)
    i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

def motor_forward_dual(motor_id1, motor_id2, speed_1=50, speed_2=50, duration=0):
    print(f"motor {motor_id1},{motor_id2} forward {speed_1},{speed_2}")
    spd1_bytes = ustruct.pack("<f", speed_1)
    spd2_bytes = ustruct.pack("<f", speed_2)
    i2c.writeto(16, bytes([motor_id1 * 4]) + spd1_bytes)
    i2c.writeto(16, bytes([motor_id2 * 4]) + spd2_bytes)
    if duration > 0:
        time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id1 * 4]) + stop_bytes)
        i2c.writeto(16, bytes([motor_id2 * 4]) + stop_bytes)

def motor_backward_dual(motor_id1, motor_id2, speed_1=50, speed_2=50, duration=0):
    print(f"motor {motor_id1},{motor_id2} backward {speed_1},{speed_2}")
    spd1_bytes = ustruct.pack("<f", -speed_1)
    spd2_bytes = ustruct.pack("<f", -speed_2)
    i2c.writeto(16, bytes([motor_id1 * 4]) + spd1_bytes)
    i2c.writeto(16, bytes([motor_id2 * 4]) + spd2_bytes)
    if duration > 0:
        time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id1 * 4]) + stop_bytes)
        i2c.writeto(16, bytes([motor_id2 * 4]) + stop_bytes)