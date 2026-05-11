import hardware
import time
from ohcode import oled
import asyncio

cross_count = 0
error = 0
lasterror = 0
sum_sensor = 0
isFinished = False


black = [3622, 3629, 2820, 3310]
white = [210, 240, 182, 186]
sensor_val = [0, 0, 0, 0]

kp = 12
ki = 0.0
kd = 5
cross_threshold = 3.7




def map_gray(gray,min_gray,max_gray,max_out):
    return (gray -min_gray) / (max_gray-min_gray) * max_out

def pid_control(error, kp, ki, kd, lasterror):
    p_term = kp * error
    i_term = ki * error
    d_term = kd * (error - lasterror)
    pid_output = p_term + i_term + d_term

    return pid_output

def turn_left():
    hardware.motor_forward_dual(0, 2, 30, 1000)

def pid_forward(target_cross_count:int):
        
        lasterror = 0
        crossing_count = 0
        isFinished = False

        base_speed = 35

        
        while not isFinished:
            gray = hardware.getgray()
            sum_sensor = 0
            for i in range(4):
                sensor_val[i] = map_gray(gray[i],white[i],black[i],1)
                sum_sensor += sensor_val[i]
                if sum_sensor > cross_threshold:
                    crossing_count += 1
                    if crossing_count >= target_cross_count:
                        isFinished = True
                        i = 4
                        
      
            # 计算误差

            error = -3 * sensor_val[0] + -1 * sensor_val[1] + 1 * sensor_val[2] + 3 * sensor_val[3]
            base_speed = 60
            
            pid_output = pid_control(error, kp, ki, kd, lasterror)
            
            left_speed = base_speed + pid_output
            right_speed = base_speed - pid_output
            
            left_speed =left_speed
            right_speed = right_speed
            lasterror = error
            
            hardware.motor_forward(0, int(left_speed))
            hardware.motor_forward(2, int(right_speed))
            
            oled.show_by_line(f"E:{error}", 1, 1)
            oled.show_by_line(f"L:{int(left_speed)}", 2, 1)
            oled.show_by_line(f"R:{int(right_speed)}", 3, 1)
            oled.show_by_line(f"Cross:{crossing_count}", 4, 1)
            oled.flush()
            if isFinished:
                hardware.motor_stop(0)
                hardware.motor_stop(2)


class ModeManager:
    def __init__(self):
        pass

    def setMode(self, id):
        self.id = id
        print(f"模式 {id}")
        if id == 1:
            self.debugMode()
        if id == 2:
            self.motoTestMode()
        if id == 3:
            self.PIDTestMode()
        if id == 4:
            self.presetMode()

    def debugMode(self):
        oled.clear()
        oled.show("调试模式")
        time.sleep(1)

        while True:
            oled.clear()
            gray = hardware.getgray()
            


        


            
            for i in range(4):
                sensor_val[i] = map_gray(gray[i],white[i],black[i],1)
            

            error = 3 * sensor_val[0] + 1 * sensor_val[1] + -1 * sensor_val[2] + -3 * sensor_val[3]
            base_speed = 60
            
            pid_output = pid_control(error, kp, ki, kd, lasterror)
            
            left_speed = base_speed + pid_output
            right_speed = base_speed - pid_output
            
            left_speed =left_speed
            right_speed = right_speed
            lasterror = error
            

            
            oled.show_by_line(f"L1:{gray[0]}", 1, 1)
            oled.show_by_line(f"L2:{gray[1]}", 2, 1)
            oled.show_by_line(f"R1:{gray[2]}", 3, 1)
            oled.show_by_line(f"R2:{gray[3]}", 4, 1)
            oled.show_by_line(f"E:{error}", 5, 1)
            oled.flush()
            time.sleep_ms(10)

    def motoTestMode(self):
        oled.clear()
        oled.show("测试模式")
        time.sleep(1)
        hardware.motor_forward_dual(0, 2, 100, 1000)

    def PIDTestMode(self):
        """
        PID 巡线模式 - 方格黑线优化版
        """
        oled.clear()
        oled.show("PID巡线模式")
        time.sleep(1)

        base_speed = 25
        lasterror = 0



        
        while True:
            gray = hardware.getgray()
            
            for i in range(4):
                sensor_val[i] = map_gray(gray[i],white[i],black[i],1)  
            
            # 计算误差

            error = -3 * sensor_val[0] + -1 * sensor_val[1] + 1 * sensor_val[2] + 3 * sensor_val[3]
            base_speed = 60
            
            pid_output = pid_control(error, kp, ki, kd, lasterror)
            
            left_speed = base_speed + pid_output
            right_speed = base_speed - pid_output
            
            left_speed =left_speed
            right_speed = right_speed
            lasterror = error
            
            hardware.motor_forward(0, int(left_speed))
            hardware.motor_forward(2, int(right_speed))
            
            oled.show_by_line(f"E:{error}", 1, 1)
            oled.show_by_line(f"L:{int(left_speed)}", 2, 1)
            oled.show_by_line(f"R:{int(right_speed)}", 3, 1)
            oled.flush()
            

            


    def presetMode(self):
        oled.clear()
        oled.show("预设模式")
        time.sleep(1)
        pid_forward(3)
        
        