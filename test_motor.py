from machine import I2C
import ustruct
import time

i2c = I2C(1)
i2c.writeto(16, bytes([255, 255]))

async def motor_forward(motor_id, speed=50, duration=0):
    print(f"motor {motor_id} forward {speed}")
    spd_bytes = ustruct.pack("<f", speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        await time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

async def motor_backward(motor_id, speed=50, duration=0):
    print(f"motor {motor_id} backward {speed}")
    spd_bytes = ustruct.pack("<f", -speed)
    i2c.writeto(16, bytes([motor_id * 4]) + spd_bytes)
    if duration > 0:
        await time.sleep_ms(duration)
        stop_bytes = ustruct.pack("<f", 0)
        i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

async def motor_stop(motor_id, duration=0):
    print(f"motor {motor_id} stop")
    if duration > 0:
        await time.sleep_ms(duration)
    stop_bytes = ustruct.pack("<f", 0)
    i2c.writeto(16, bytes([motor_id * 4]) + stop_bytes)

import asyncio

async def test_motors():
    print("测试电机 m1 (ID=0)...")
    await motor_forward(0, 500, 1000)
    await motor_backward(0, 500, 1000)

    print("测试电机 m2 (ID=2)...")
    await motor_forward(2, 500, 1000)
    await motor_backward(2, 500, 1000)
    await motor_stop(2, 1000)       

print("测试完成")