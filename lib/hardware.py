from machine import I2C
import ustruct

from ohcode import adc
import asyncio

i2c = I2C(1)
i2c.writeto(16, bytes([255, 255]))


adc1 = adc(1)
adc2 = adc(2)
adc13 = adc(13)
adc14 = adc(14)
sensors = [adc14, adc1, adc2, adc13]

def getgray(gray: list):
    for i in range(4):
        gray[i] = sensors[i].read_analog()



async def motor_forward(motor_id, speed=50, duration=0):
    """异步版本：启动电机，如果duration>0则在指定时间后自动停止，期间不阻塞其他任务"""
    print(f"motor {motor_id} forward {speed}")
    spd_bytes = ustruct.pack("<f", speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        await asyncio.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

async def motor_backward(motor_id, speed=50, duration=0):
    """异步版本：启动电机，如果duration>0则在指定时间后自动停止，期间不阻塞其他任务"""
    print(f"motor {motor_id} backward {speed}")
    spd_bytes = ustruct.pack("<f", -speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        await asyncio.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

async def motor_stop(motor_id):
    """异步版本：停止电机，期间不阻塞其他任务"""

    print(f"motor {motor_id} stop")
    stop_bytes = ustruct.pack("<f", 0)
    i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

async def motor_forward_dual(motor_id1, motor_id2, speed_1=50, speed_2=50, duration=0):
    """异步版本：同时启动两个电机，如果duration>0则在指定时间后自动停止，期间不阻塞其他任务"""
    print(f"motor {motor_id1},{motor_id2} forward {speed_1},{speed_2}")
    spd1_bytes = ustruct.pack("<f", speed_1)
    spd2_bytes = ustruct.pack("<f", speed_2)
    i2c.writeto(16, bytes([motor_id1 * 4]) + spd1_bytes)
    i2c.writeto(16, bytes([motor_id2 * 4]) + spd2_bytes)
    if duration > 0:
        await asyncio.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id1 * 4]) + stop_bytes)
        i2c.writeto(16, bytes([motor_id2 * 4]) + stop_bytes)

async def motor_backward_dual(motor_id1, motor_id2, speed_1=50, speed_2=50, duration=0):
    """异步版本：同时启动两个电机，如果duration>0则在指定时间后自动停止，期间不阻塞其他任务"""
    print(f"motor {motor_id1},{motor_id2} backward {speed_1},{speed_2}")
    spd1_bytes = ustruct.pack("<f", -speed_1)
    spd2_bytes = ustruct.pack("<f", -speed_2)
    i2c.writeto(16, bytes([motor_id1 * 4]) + spd1_bytes)
    i2c.writeto(16, bytes([motor_id2 * 4]) + spd2_bytes)
    if duration > 0:
        await asyncio.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id1 * 4]) + stop_bytes)
        i2c.writeto(16, bytes([motor_id2 * 4]) + stop_bytes)

async def reset_motor_encoder_value(motor_id):
    """
        清空电机编码值
    """
    i2c.writeto(16,bytes([32+motor_id*4,0,0,0,0]))
    await asyncio.sleep_ms(5)

def get_motor_encoder_value(motor_id):
    """
        返回电机编码值
    """
    encoder_value = 0
    try:
        i2c.writeto(16,bytes([254, 32+4*motor_id]))
        encoder_value=i2c.readfrom(16, 4)
    except:
        return 0
    return ustruct.unpack('f', encoder_value)[0]

async   def set_servo(servo_id, deg, min_t=0.5,max_t=2.5, max_angle=180, t=20):
    """
        舵机设置操控
        servo_id:舵机id
        deg:旋转角度
        max_angle:最大角度

    """
    duty = (min_t+(deg/max_angle)*(max_t-min_t))/t*100
    i2c.writeto(16,bytes([16 + servo_id*4]) + ustruct.pack('<f', duty))