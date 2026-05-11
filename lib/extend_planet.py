import time
from machine import I2C, Pin, ADC, PWM
from openbrother import ds18b20
from ohcode import dht
from openbrother import ultrasonic
import array

class ColorList:
    red = "red"
    green = "green"
    blue = "blue"
    cyan = "cyan"
    magenta = "magenta"
    yellow = "yellow"
    white = "white"

# APDS-9960 I2C地址及寄存器定义
APDS9960_ADDR = 0x39
APDS9960_ENABLE = 0x80
APDS9960_ATIME = 0x81
APDS9960_CONTROL = 0x8F
APDS9960_STATUS = 0x93
APDS9960_CDATAL = 0x94
APDS9960_CDATAH = 0x95
APDS9960_RDATAL = 0x96
APDS9960_RDATAH = 0x97
APDS9960_GDATAL = 0x98
APDS9960_GDATAH = 0x99
APDS9960_BDATAL = 0x9A
APDS9960_BDATAH = 0x9B
APDS9960_GCONF4 = 0xAB
APDS9960_AICLEAR = 0xE7

# TCS3472 I2C地址及寄存器定义
TCS3472_ADDR = 0x43

class PlanetX:
    def __init__(self):
        self.i2c = I2C(id=1, sda=Pin(20), scl=Pin(19), freq=100_000)
        self.TrackBit_state_value = 0
        self.preUltrasonicValue = 0
        self.dht11_init_flag = False
        self.collection = {}
        # 初始化颜色传感器标志位
        self.color_first_init = False
        self.color_new_init = False

    def abs(self, x):
        return -x if x < 0 else x

    def delayMs(self, ms):
        time.sleep(ms * 0.001)

    def delayUs(self, us):
        time.sleep(us * 0.000001)

    def PortPinChooseOne(self,port) :
        if(port == 0):
            pinport = 1
        elif(port == 1):
            pinport = 2
        elif(port == 2):
            pinport = 13
        elif(port == 3):
            pinport = 15
        return pinport
    def PortPinChooseTwo(self,port) :
        if(port == 0):
            pinport = 8
        elif(port == 1):
            pinport = 12
        elif(port == 2):
            pinport = 14
        elif(port == 3):
            pinport = 16
        return pinport
    
    def map_value(self,x, in_min, in_max, out_min, out_max): 
        if(x <= in_min) :
            return out_min
        if(x >= in_max) :
            return out_max
        return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min 

    def ds18b20_read_temp(self,pin_num, format) :
        pin_num = self.PortPinChooseTwo(pin_num)
        try:
            ds18b20_0 = ds18b20(Pin(pin_num, Pin.IN))
            temperature = ds18b20_0.read()
            # 根据条件返回摄氏度或华氏度
            return (temperature if format == 0 else (temperature * 1.8) + 32)
        except Exception as e: 
            return None

    def dht11sensor_read(self,pin_num, option):
        self.delayMs(1000)
        pin_num = self.PortPinChooseTwo(pin_num)
        try:
            if (self.dht11_init_flag != True) :
                self.collection[pin_num] = dht(pin_num)
                self.dht11_init_flag = True
            dhtt = self.collection[pin_num]
            return dhtt.humi() if option else dhtt.temp()
        except Exception as e: 
            return None
    
    def double_trackingsensor_read(self,pin_num, status) :
        pin_1 = self.PortPinChooseOne(pin_num)
        pin_2 = self.PortPinChooseTwo(pin_num)
        path_1_value = Pin(pin_1, mode=Pin.IN,pull=Pin.PULL_UP).value()
        path_2_value = Pin(pin_2, mode=Pin.IN,pull=Pin.PULL_UP).value()
        return (status == ((path_1_value << 1) |  path_2_value))
    
    def PM25sensor_read(self,pin_num) :
        pin_num = self.PortPinChooseTwo(pin_num)
        pin = Pin(pin_num, mode=Pin.IN,pull=Pin.PULL_UP)
        while pin.value() == 0:
            continue
        pm25 = time.ticks_ms()
        while pin.value() == 1:
            continue
        pm25 = time.ticks_ms()-pm25
        return pm25
    
    def PIRsensor_read(self,pin_num) :
        pin_num = self.PortPinChooseTwo(pin_num)
        return (Pin(pin_num, mode=Pin.IN,pull=Pin.PULL_UP).value() == 1)
    
    def ultrasonic_read(self,port,uint):
        if(port == 0):
            pinT = Pin(1, Pin.OUT)
            pinE = Pin(8, Pin.IN)
        elif(port == 1):
            pinT = Pin(2, Pin.OUT)
            pinE = Pin(12, Pin.IN)
        elif(port == 2):
            pinT = Pin(13, Pin.OUT)
            pinE = Pin(14, Pin.IN)
        elif(port == 3):
            pinT = Pin(15, Pin.OUT)
            pinE = Pin(16, Pin.IN)
        ultrasonicSenor = ultrasonic(pinE, pinT)
        try:
            if uint == 0:
                value = ultrasonicSenor.distance()/10
                if(value < 400):
                    self.preUltrasonicValue = value
                    return value
                else:
                    return self.preUltrasonicValue
            else:
                value = ultrasonicSenor.distance()
                if(value < 4000):
                    self.preUltrasonicValue = value
                    return value
                else:
                    return self.preUltrasonicValue
        except Exception as e: 
            return None
    
    def crashsensor_read(self,pin_num) :
        pin_num = self.PortPinChooseTwo(pin_num)
        return (Pin(pin_num, mode=Pin.IN,pull=Pin.PULL_UP).value() == 0)
    
    def magnetsensor_write(self,pin_num, statu) :
        pin_num = self.PortPinChooseOne(pin_num)
        pin_num = Pin(pin_num, Pin.OUT)
        if (statu == 0) :
            pin_num.value(0)
        else :
            pin_num.value(1)

    def lasersensor_write(self,pin_num, statu) :
        pin_num = self.PortPinChooseTwo(pin_num)
        pin_num = Pin(pin_num, Pin.OUT)
        if (statu == 0) :
            pin_num.value(0)
        else :
            pin_num.value(1)

    def motorfansensor_write(self,pin_num, statu, speed) :
        pin_num = self.PortPinChooseOne(pin_num)
        if (statu == 1) :
            if (speed <= 0) :
                speed = 0
                pin_num = Pin(pin_num, Pin.OUT)
                pin_num.value(0)
                return
            # 初始化 PWM 引脚
            pwm = PWM(Pin(pin_num), freq=10000)  # 设置 PWM 频率为 10kHz

            # 根据速度设置占空比
            duty_cycle = self.map_value(speed, 0, 100, 300, 1023)  # 将速度映射到 350-1023 范围(358才开始转动)
            pwm.duty(int(duty_cycle))  # 设置 PWM 占空比
        else :
            pin_num = Pin(pin_num, Pin.OUT)
            pin_num.value(0)

    def ledsensor_write(self,pin_num, statu, light) :
        pin_num = self.PortPinChooseOne(pin_num)
        if (statu == 1) :
            # 初始化 PWM 引脚
            if (light <= 0) :
                light = 0
                pin_num = Pin(pin_num, Pin.OUT)
                pin_num.value(0)
                return  
            pwm = PWM(Pin(pin_num), freq=10000)  # 设置 PWM 频率为 10kHz

            # 根据速度设置占空比
            duty_cycle = self.map_value(light, 0, 100, 0, 1023)  # 将速度映射到 350-1023 范围(358才开始转动) 
            pwm.duty(int(duty_cycle))  # 设置 PWM 占空比
        else :
            pin_num = Pin(pin_num, Pin.OUT)
            pin_num.value(0)

    def buttoncd_read(self,pin_num, status) :
        pin_1 = self.PortPinChooseOne(pin_num)
        pin_2 = self.PortPinChooseTwo(pin_num)
        path_1_value = 1 if Pin(pin_2, mode=Pin.IN,pull=Pin.PULL_UP).value() == 0 else 0
        path_2_value = 1 if Pin(pin_1, mode=Pin.IN,pull=Pin.PULL_UP).value() == 0 else 0
        return (status == ((path_1_value << 1) |  path_2_value))

    def dustsensor_read(self,pin_num) :
        adc_pin = self.PortPinChooseOne(pin_num)
        led_pin = self.PortPinChooseTwo(pin_num)
        adc_pin = Pin(adc_pin, Pin.IN)
        led_pin = Pin(led_pin, Pin.OUT)
        led_pin.value(0)  # 拉低 LED 引脚
        timee = time.ticks_ms()
        voltage = 0
        while time.ticks_ms() - timee <= 2 :
            voltagetemp = ADC(adc_pin).read()
            if voltagetemp > voltage :
                voltage = voltagetemp
        led_pin.value(1)  # 拉高 LED 引脚

        voltage = self.map_value(voltage, 0, 4095, 0, 1023)
        voltage = self.map_value(voltage, 0, 1023, 0, 3100 / 2 * 3)

        # 计算 PM2.5 浓度
        dust = (voltage - 380) * 5 / 29
        if dust < 0:
            dust = 0
        return round(dust)

    def gasvalue_read(self,list,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        value = voltage / 100
        value = self.map_value(value, 0, 3300, 0, 1023)
        return value
        
    def UVsensor_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        UVlevel = voltage / 100
        voltage = self.map_value(voltage, 0, 3300, 0, 1023)
        if (UVlevel > 625) :
            UVlevel = 625
        UVlevel = self.map_value(
            UVlevel,
            0,
            625,
            0,
            15
        )
        return round(UVlevel)
    
    def waterLevelsensor_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        voltage = voltage / 100
        voltage = self.map_value(voltage, 0, 3300, 0, 1023)
        voltage = self.map_value(voltage, 50, 600, 0, 100)
        return int(voltage)
    
    def soilHumiditysensor_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        voltage = voltage / 100
        voltage = self.map_value(voltage, 0, 3300, 0, 1023)
        voltage = self.map_value(voltage, 0, 1023, 0, 100)
        return int(100 - voltage)
    
    def lightsensor_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        voltage = voltage / 100
        voltage = self.map_value(voltage, 0, 3300, 0, 1023)
        if (voltage < 200) :
            voltage = self.map_value(voltage, 0, 200, 0, 1600)
        else :
            voltage = self.map_value(voltage, 200, 1024, 1600, 14000)
        return int(voltage)
    
    def noisesensor_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        adc = ADC(pin_num)
        # 读取 n 次引脚值并计算平均值  
        arr = []
        # for i in range(100) : arr.append(self.map_value(adc.read(), 0, 3300, 0, 1023))
        for i in range(1000) : 
            arr.append(adc.read())
        level = sum(arr) / len(arr)
        
        # 分类计数和求和  
        h = 0  # 高于平均值的计数  
        l = 0  # 低于平均值的计数  
        sumh = 0  # 高于平均值的总和  
        suml = 0  # 低于平均值的总和  
        for i in range(len(arr)) :
            voltage = arr[i]
            if voltage > level:  
                h += 1  
                sumh += voltage  
            else:  
                l += 1  
                suml += voltage  

        # 防止除数为零的情况  
        if h == 0:  
            avg_h = level  
        else:  
            avg_h = sumh / h  
        if l == 0:  
            avg_l = level  
        else:  
            avg_l = suml / l  

        # 计算噪声级别  
        noise = abs(avg_h - avg_l) 
        if noise <= 1000:  
            noise = self.map_value(noise, 650, 900, 0, 32)
        elif noise <= 1500:  
            noise = self.map_value(noise, 900, 1500, 33, 231)
        elif noise <= 3300:  
            noise = self.map_value(noise, 1500, 2300, 231, 1023)
        if noise < 0:  
            noise = 0
        if noise <= 4:  
            noise = self.map_value(noise, 0, 4, 30, 50)  
        elif noise <= 8:  
            noise = self.map_value(noise, 4, 8, 50, 55)  
        elif noise <= 14:  
            noise = self.map_value(noise, 9, 14, 55, 60)  
        elif noise <= 32:  
            noise = self.map_value(noise, 15, 32, 60, 70)  
        elif noise <= 60:  
            noise = self.map_value(noise, 33, 60, 70, 75)  
        elif noise <= 100:  
            noise = self.map_value(noise, 61, 100, 75, 80)  
        elif noise <= 150:  
            noise = self.map_value(noise, 101, 150, 80, 85)  
        elif noise <= 231:  
            noise = self.map_value(noise, 151, 231, 85, 90)  
        else:  
            noise = self.map_value(noise, 231, 1023, 90, 120)  
        return int(noise)
    
    def trimpot_read(self,pin_num) :
        pin_num = self.PortPinChooseOne(pin_num)
        voltage = 0
        for i in range(100) :
            voltage += ADC(pin_num).read()
        voltage = voltage / 100
        return round(self.map_value(voltage, 5, 3300, 0, 1023))
    
    def i2c_write_color(self, addr, reg, value):
        try:
            buf = bytearray([reg, value])
            self.i2c.writeto(addr, buf)
        except Exception as e:
            pass

    def i2c_read_color(self, addr, reg, length=1):
        try:
            self.i2c.writeto(addr, bytearray([reg]))
            return self.i2c.readfrom(addr, length)[0]
        except Exception as e:
            return None

    def read_16bit_data(self, addr, reg):
        low = self.i2c_read_color(addr, reg)
        high = self.i2c_read_color(addr, reg + 1)
        return (high << 8) | low

    def rgb2hsl(self, color_r, color_g, color_b):
        Hue = 0
        R = color_r * 100 / 255
        G = color_g * 100 / 255
        B = color_b * 100 / 255
        maxVal = max(R, G, B)
        minVal = min(R, G, B)
        Delta = maxVal - minVal

        if Delta <= 0:
            Hue = 180
        elif maxVal == R and G >= B:
            Hue = (60 * ((G - B) * 100 / Delta)) / 100
        elif maxVal == R and G < B:
            Hue = (60 * ((G - B) * 100 / Delta) + 360 * 100) / 100
        elif maxVal == G:
            Hue = (60 * ((B - R) * 100 / Delta) + 120 * 100) / 100
        elif maxVal == B:
            Hue = (60 * ((R - G) * 100 / Delta) + 240 * 100) / 100
        return Hue

    def init_module(self):
        self.i2c_write_color(APDS9960_ADDR, APDS9960_ATIME, 0xFE)
        self.i2c_write_color(APDS9960_ADDR, APDS9960_CONTROL, 0x03)
        self.i2c_write_color(APDS9960_ADDR, APDS9960_ENABLE, 0x00)
        self.i2c_write_color(APDS9960_ADDR, APDS9960_GCONF4, 0x00)
        self.i2c_write_color(APDS9960_ADDR, APDS9960_AICLEAR, 0x00)
        self.i2c_write_color(APDS9960_ADDR, APDS9960_ENABLE, 0x01)
        self.color_first_init = True

    def colorMode(self):
        tmp = self.i2c_read_color(APDS9960_ADDR, APDS9960_ENABLE) | 0x2
        self.i2c_write_color(APDS9960_ADDR, APDS9960_ENABLE, tmp)

    def readcolor_read(self):
        try:
            """

            读取当前颜色HUE值

            Returns:
                hue HUE颜色系统中的颜色,根据色环判断具体颜色
            """
            c = 0
            r = 0
            g = 0
            b = 0
            temp_c = 0
            temp_r = 0
            temp_g = 0
            temp_b = 0
            temp = 0

            if not self.color_first_init and not self.color_new_init:
                i = 0
                while i < 20:
                    try:
                        i += 1
                        buf = bytearray([0x81, 0xCA])
                        self.i2c.writeto(TCS3472_ADDR, buf)
                        buf = bytearray([0x80, 0x17])
                        self.i2c.writeto(TCS3472_ADDR, buf)
                        self.delayMs(50)
            
                        if (self.i2c_read_color(TCS3472_ADDR, 0xA4) + self.i2c_read_color(TCS3472_ADDR, 0xA5) * 256) != 0:
                            self.color_new_init = True
                            break
                    except:
                        continue

            if self.color_new_init:
                self.delayMs(100)
                c = self.i2c_read_color(TCS3472_ADDR, 0xA6) + self.i2c_read_color(TCS3472_ADDR, 0xA7) * 256
                r = self.i2c_read_color(TCS3472_ADDR, 0xA0) + self.i2c_read_color(TCS3472_ADDR, 0xA1) * 256
                g = self.i2c_read_color(TCS3472_ADDR, 0xA2) + self.i2c_read_color(TCS3472_ADDR, 0xA3) * 256
                b = self.i2c_read_color(TCS3472_ADDR, 0xA4) + self.i2c_read_color(TCS3472_ADDR, 0xA5) * 256

                r *= 0.50713
                g *= 0.320712
                b *= 0.27556
                c *= 0.3

                if r > b and r > g:
                    b *= 1.18
                    g *= 0.95

                temp_c = c
                temp_r = r
                temp_g = g
                temp_b = b

                r = min(r, 4095.9356)
                g = min(g, 4095.9356)
                b = min(b, 4095.9356)
                c = min(c, 4095.9356)

                if temp_b < temp_g:
                    temp = temp_b
                    temp_b = temp_g
                    temp_g = temp

            else:
                if not self.color_first_init:
                    self.init_module()
                    self.colorMode()
                tmp = self.i2c_read_color(APDS9960_ADDR, APDS9960_STATUS) & 0x1
                while not tmp:
                    self.delayMs(5)
                    tmp = self.i2c_read_color(APDS9960_ADDR, APDS9960_STATUS) & 0x1

                c = self.i2c_read_color(APDS9960_ADDR, APDS9960_CDATAL) + self.i2c_read_color(APDS9960_ADDR, APDS9960_CDATAH) * 256
                r = self.i2c_read_color(APDS9960_ADDR, APDS9960_RDATAL) + self.i2c_read_color(APDS9960_ADDR, APDS9960_RDATAH) * 256
                g = self.i2c_read_color(APDS9960_ADDR, APDS9960_GDATAL) + self.i2c_read_color(APDS9960_ADDR, APDS9960_GDATAH) * 256
                b = self.i2c_read_color(APDS9960_ADDR, APDS9960_BDATAL) + self.i2c_read_color(APDS9960_ADDR, APDS9960_BDATAH) * 256

            avg = c / 3
            r = r * 255 / avg
            g = g * 255 / avg
            b = b * 255 / avg
            hue = self.rgb2hsl(r, g, b)

            if self.color_new_init and hue >= 180 and hue <= 201 and temp_c >= 6000 and ((temp_b - temp_g) < 1000 or (temp_r > 4096 and temp_g > 4096 and temp_b > 4096)):
                temp_c = temp_c / 15000 * 13000
                hue = 180 + (13000 - temp_c) / 1000.0

            return hue
        except Exception as e:
            return None

    def checkcolor_read(self, color):
        try:
            hue = self.readcolor_read()
            if color == ColorList.red:
                if hue > 330 or hue < 20:
                    return True
                else:
                    return False
            elif color == ColorList.green:
                if 120 < hue < 180:
                    return True
                else:
                    return False
            elif color == ColorList.blue:
                if 210 < hue < 270:
                    return True
                else:
                    return False
            elif color == ColorList.cyan:
                if 190 < hue < 210:
                    return True
                else:
                    return False
            elif color == ColorList.magenta:
                if 260 < hue < 330:
                    return True
                else:
                    return False
            elif color == ColorList.yellow:
                if 30 < hue < 120:
                    return True
                else:
                    return False
            elif color == ColorList.white:
                if 180 <= hue < 190:
                    return True
                else:
                    return False
        except Exception as e:
            return False
        
    def trackbit_get_state_value(self):
        self.delayMs(4)
        try:
            buf = array.array('B', [4])
            self.i2c.writeto(0x1A, buf)
            self.TrackBit_state_value = self.i2c.readfrom(0x1A,1)[0]
            self.delayMs(5)
        except Exception as e:
            self.delayMs(5)

    def trackbit_get_offset(self):
        try:
            buf = array.array('B', [5])
            self.i2c.writeto(0x1A, buf)
            offsetH = self.i2c.readfrom(0x1A,1)[0]
            buf = array.array('B', [6])
            self.i2c.writeto(0x1A, buf)
            offsetL = self.i2c.readfrom(0x1A,1)[0]
            offset = (offsetH << 8) | offsetL
            if(offset > 6000):
                offset = 6000
            elif(offset < 0):
                offset = 0
            return offset-3000
        except Exception as e: 
            return None
    
    def trackbit_channel_state(self,channel,state):
        try:
            buf = array.array('B', [4])
            self.i2c.writeto(0x1A, buf)
            TempVal = self.i2c.readfrom(0x1A,1)[0]
            # 根据 state 参数检查通道状态
            if state == 0:
                # 检查通道是否为低电平
                return not (TempVal & (1 << channel))
            else:
                # 检查通道是否为高电平
                return bool(TempVal & (1 << channel))
        except Exception as e: 
            return False
            
    def trackbit_state(self,state):
        return True if self.TrackBit_state_value == state else False
    
    def trackbit_get_gray(self,channel):
        try:
            buf = array.array('B', [channel])
            self.i2c.writeto(0x1A, buf)
            return self.i2c.readfrom(0x1A,1)[0]
        except Exception as e: 
            return None
    