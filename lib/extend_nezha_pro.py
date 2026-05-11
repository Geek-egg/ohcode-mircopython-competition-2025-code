import time
from machine import I2C, Pin
#from ohcode import OLED
import array

class NezhaPro:
    def __init__(self):
        self.i2c = I2C(id=1, sda=Pin(20), scl=Pin(19), freq=100_000)
        self.i2cAddr = 0x10
        self.servoSpeedGlobal = 900
        self.motorWorkdoneTimeArr = [0, 0, 0, 0]
        self.relativeAngularArr = [0, 0, 0, 0]
        self.motorLeftGlobal = 0
        self.motorRightGlobal = 0
        self.wheelPerimeter = 0

    def abs(self, x):
        return -x if x < 0 else x

    def delayMs(self, ms):
        time.sleep(ms * 0.001)
    
    def motorDelay(self, motor, speed, motorFunction):
        now = time.ticks_ms()
        motorWorkdoneTime = self.motorWorkdoneTimeArr[motor - 1]
        if (now < motorWorkdoneTime):
            time.sleep((motorWorkdoneTime - now) * 0.001)
            now = time.ticks_ms()
        if (speed == 0 or self.servoSpeedGlobal == 0):
            self.motorWorkdoneTimeArr[motor - 1] = 0
            return
        if (motorFunction == 1):
            self.motorWorkdoneTimeArr[motor - 1] = now + speed * 360000.0 / self.servoSpeedGlobal + 500
        elif(motorFunction == 3):
            self.motorWorkdoneTimeArr[motor - 1] = now + (speed * 1000)
        elif(motorFunction == 2):
            self.motorWorkdoneTimeArr[motor - 1] = now + speed * 1000.0 / self.servoSpeedGlobal + 500

    # Nazha运行（圈/度/秒）
    def __move(self, motor, direction, mode, value, isDelay):
        value = int(value)
        if (isDelay):
            self.motorDelay(motor, value, mode)
        else:
            self.motorDelay(motor, 0, 1)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = direction
        buf[4] = 0x70
        buf[5] = (value >> 8) & 0xFF
        buf[6] = mode
        buf[7] = (value >> 0) & 0xFF
        self.i2c.writeto(self.i2cAddr, bytes(buf))

    def move(self, motor, direction, speed, mode, value, isDelay):
        self.__setServoSpeed(speed)
        self.__move(motor, direction, mode, value, isDelay)

    # Nazha转至绝对角度
    def moveToAbsAngle(self, motor, turnMode, angle, isDelay):
        angle = int(angle)
        while (angle < 0):
            angle += 360
        if(isDelay):
            self.motorDelay(motor, 0.5, 1)
        else:
            self.motorDelay(motor, 0, 1)

        angle %= 360
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = 0x00
        buf[4] = 0x5D
        buf[5] = (angle >> 8) & 0XFF
        buf[6] = turnMode
        buf[7] = (angle >> 0) & 0XFF
        self.i2c.writeto(self.i2cAddr, bytes(buf))
        time.sleep(0.01)

    def nezha2MotorStart(self, motor, direction):
        self.motorDelay(motor, 0, 1)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = direction
        buf[4] = 0x5E
        buf[5] = 0x00
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))

    # Nazha 关闭电机
    def stop(self, motor):
        self.motorDelay(motor, 0, 1)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = 0x00
        buf[4] = 0x5F
        buf[5] = 0x00
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))

    def __start(self, motor, direction, speed):
        self.motorDelay(motor, 0, 1)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = direction
        buf[4] = 0x60
        buf[5] = int(speed)
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))

    # Nazha 启动电机
    def start(self, motor, speed):
        self.__start(motor, 1 if speed > 0 else 2, self.abs(speed))

    # Nazha读取角度
    def readAngle(self, motor):
        self.delayMs(4)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = 0x00
        buf[4] = 0x46
        buf[5] = 0x00
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))
        self.delayMs(4)
        arr = self.i2c.readfrom(self.i2cAddr, 4)
        value = (arr[3] << 24) | (arr[2] << 16) | (arr[1] << 8) | (arr[0])
        if (arr[3] & 0x80):
            value = value - 0xFFFFFFFF - 1
        return value
    # Nazha读取绝对角度
    def readAbsAngle(self, motor):
        position = self.readAngle(motor)
        while (position < 0):
            position += 3600
        return (position % 3600) * 0.1
    
    # Nazha读取相对角度
    def readRelAngle(self, motor):
        return (self.readAngle(motor) - self.relativeAngularArr[motor - 1]) * 0.1
    
    # Nazha读取速度
    def readSpeed(self, motor):
        self.delayMs(4)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = 0x00
        buf[4] = 0x47
        buf[5] = 0x00
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))
        self.delayMs(4)
        arr = self.i2c.readfrom(self.i2cAddr, 2)
        retData = (arr[1] << 8) | (arr[0])
        retData = retData * 0.0926
        return int(retData) if (retData * 10) % 10 < 5 else int(retData + 1) 
    
    # Nazha归零
    def reset(self, motor):
        self.motorDelay(motor, 1, 1)
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = motor
        buf[3] = 0x00
        buf[4] = 0x1D
        buf[5] = 0x00
        buf[6] = 0xF5
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))
        self.relativeAngularArr[motor - 1] = 0

    # Nazha设置相对角度清零
    def resetRelAngleValue(self, motor):
        self.relativeAngularArr[motor - 1] = self.readAngle(motor)


    # Nazha设置组合电机
    def setComboMotor(self, motor_l, motor_r):
        self.motorLeftGlobal = motor_l
        self.motorRightGlobal = motor_r
        
    # Nazha 组合以speed向/前后移动
    def comboRun(self, speed, direction):
        if(speed < 0):
            speed = 0
        elif(speed > 100):
            speed = 100
        
        self.__start(self.motorLeftGlobal, direction % 2 + 1, speed)
        self.__start(self.motorRightGlobal, (direction + 1) % 2 + 1, speed)

    # Nazha 组合停止
    def comboStop(self):
        self.stop(self.motorLeftGlobal)
        self.stop(self.motorRightGlobal)

    # Nazha 设置车轮周长
    def setWheelPerimeter(self, value):
        self.wheelPerimeter = value

    # Nazha 组合设移动(圈/度/秒/厘米)
    def comboMove(self, direction, speed, value, mode):
        if(mode == 4):
            value = 360 * value / self.wheelPerimeter
            mode = 2
        self.__setServoSpeed(speed)
        self.__move(self.motorLeftGlobal, direction % 2 + 1, mode, int(value), 1)
        self.__move(self.motorRightGlobal, (direction + 1) % 2 + 1, mode, int(value), 1)

    # Nazha 组合设左右轮速度
    def comboStart(self, speed_l, speed_r):
        self.start(self.motorLeftGlobal, -speed_l)
        self.start(self.motorRightGlobal, speed_r)

    # Nazha 读取版本号
    def readVersion(self):
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = 0x00
        buf[3] = 0x00
        buf[4] = 0x88
        buf[5] = 0x00
        buf[6] = 0x00
        buf[7] = 0x00
        self.i2c.writeto(self.i2cAddr, bytes(buf))
        self.delayMs(4)
        arr = self.i2c.readfrom(self.i2cAddr, 3)
        version = 'V'
        for i in range(3):
            if(i):
                version += '.'
            version += str(arr[i])
        return version

    def __setServoSpeed(self, speed):
        speed = int(speed)
        speed *= 9
        self.servoSpeedGlobal = speed
        buf = array.array('B', [0] * 8)
        buf[0] = 0xFF
        buf[1] = 0xF9
        buf[2] = 0x00
        buf[3] = 0x00
        buf[4] = 0x77
        buf[5] = (speed >> 8) & 0XFF
        buf[6] = 0x00
        buf[7] = (speed >> 0) & 0XFF
        self.i2c.writeto(self.i2cAddr, bytes(buf))
            