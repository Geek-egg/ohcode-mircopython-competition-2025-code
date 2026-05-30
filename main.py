from ohcode import button
from ohcode import beep
from machine import I2C
from ohcode import oled
from openbrother import sentry
import hardware
from ohcode import rgb
from ohcode import sle











import asyncio



#对象初始化
#-------------------------
beep = beep() #蜂鸣器对象
nearlink = sle()#星闪对象
buttonA = button(1) #按钮A对象
buttonB = button(2) #按钮B对象
i2c = I2C(1) #I2C对象
oled_lock = asyncio.Lock() #异步锁对象
board_rgb = rgb()#初始化版载LED RGB
#-------------------------

#初始化变量
#-------------------------

#设置主页变量
mode_count =6 #模式数量
mode_index = 0 #当前模式
sensor_values = [0, 0, 0, 0] #传感器值列表
sensor_normalized = [0.0, 0.0, 0.0, 0.0] #归一化传感器值列表
curColor = [''] * 4  #识别到的颜色
chineseColor = [''] * 4  #识别到的颜色
detected_items = ["","温度","磷酸盐","硝酸盐"] 
#设置模式变量
select_mode = 0 #选择的模式
#pid控制变量
kp = 5.5 #比例系数
ki = 0.0 #积分系数
kd = 1.5 #微分系数
cross_threshold = 2.4 #越过线的传感器值阈值
turn_threshold = 1.7 #转向的传感器值阈值
white = [500, 500, 500, 500] #白线灰度值
black = [2000, 3000, 2400, 2000] #黑线灰度
sensor_sum = 0 #传感器值总和
l2r1_sum = 0 #l2和r1传感器的值总和
postion_state = 0 #位置状态，0表示在线上，1表示越过线，-1表示丢失线
cross_count = 0 #越过线计数
isFinish = False #任务完成标志
target_cross_c = 0 #目标越过线数量
i2c0 = I2C(1,freq=400000)
sentry = sentry(0x4,0x60)#创建sentry摄像头对象
scan_block_count = 0
#-------------------------


#-------------------------函数定义-------------------------#

#灰度值映射
def map_gray(curret_gray,min_gray,max_gray,max_out):
    if curret_gray > max_gray:
        gray = max_gray
    elif curret_gray < min_gray:
        gray = min_gray
    else:
        gray = curret_gray
    return (gray -min_gray) / (max_gray-min_gray) * max_out



# PID控制
def pid_control(error, kp, ki, kd, lasterror):
    p_term = kp * error
    i_term = ki * error
    d_term = kd * (error - lasterror)
    pid_output = p_term + i_term + d_term
    return pid_output

#板载LED控制
def set_board_led(led_id:int,color:str):
    """
        控制板载LED颜色
        led_id:第几个led
        color:颜色
    """
    board_rgb[led_id] = color
    board_rgb.show()
    pass

#获取Sentry2摄像头的颜色
#pass

#传感器更新
def update_sensor_values():
    global sensor_sum,l2r1_sum
    hardware.getgray(sensor_values) #调用硬件接口读取传感器值,并将结果存储在传入的列表中
    for i in range(4):
        sensor_normalized[i] = map_gray(sensor_values[i],white[i],black[i],1)
        sensor_sum = sum(sensor_normalized)
        l2r1_sum = sensor_normalized[1] + sensor_normalized[2]
    print(f"Sensor Values: {sensor_values}, Normalized: {sensor_normalized}, Sum: {sensor_sum}")
#-------------------------函数定义-------------------------#


#-------------------------任务函数-------------------------#
# 任务函数定义区，定义每个模式对应的异步任务函数，主函数根据菜单选择切换到对应的任务

#菜单任务
async def menu_task():
    global mode_index
    mode_index = -1 #初始为-1，第一次按下按钮A时变为0，显示第一个模式
    while True:
        if buttonA.is_pressed():
            mode_index = (mode_index + 1) % mode_count
            async with oled_lock:#使用异步锁保护OLED显示，避免多个任务同时操作OLED导致显示混乱
                oled.clear()
                oled.show_by_line(f"Mode {mode_index + 1}", 1, 1)
                oled.flush()
            await asyncio.sleep_ms(200) #防抖延时


        if buttonB.is_pressed():
            print(f"Selected Mode: {mode_index + 1}")
            await asyncio.sleep_ms(200) #防抖延时
            break #退出菜单任务，切换到选定的模式任务
            
           
        await asyncio.sleep_ms(100) #避免过度占用CPU


#调试任务
async def debug_task():
    print("Entering Debug Mode")
    while True:
        update_sensor_values() #更新传感器值
        async with oled_lock:
            oled.clear()
            for i in range(4):
                oled.show_by_line(f"Sensor {i}: {sensor_values[i]}  ", i + 1, 0)
            oled.show_by_line(f"e:{ (-3 * sensor_normalized[0]  + -1 * sensor_normalized[1] + 1 * sensor_normalized[2] + 3 * sensor_normalized[3])}", 5, 0)
            oled.flush()
        await asyncio.sleep_ms(500) #每500ms更新一次灰度值显示
        if buttonB.is_pressed():
            async with oled_lock:
                oled.clear()
                oled.show_by_line(f"Exiting Debug Mode", 1, 1)
                oled.flush()
                await asyncio.sleep_ms(1000) #显示退出信息1秒
                oled.clear()
                oled.flush()
            break #按下按钮B退出调试模式

#显示电机编码值
async def show_encoder_value_task():
    while True:
        async with oled_lock:
            oled.clear
            oled.show_by_line(f"M1:{hardware.get_motor_encoder_value(0)} M2:{hardware.get_motor_encoder_value(2)}",1,0)
            oled.flush
        await asyncio.sleep_ms(100)
        if buttonB.is_pressed:
            await asyncio.sleep_ms(200)
            break
        
        



#pid控制任务
async def pid_control_task(target_cross_count,lost_line_mode = False,backup_enabled = False,normal_speed = 55,isFirstSlow=False,low_speed = 45):
    global isFinish, cross_count,target_cross_c,kp,cross_count_ms
    target_cross_c = target_cross_count
    await asyncio.sleep_ms(100)
    isFinish = False 
    lasterror = 0
    cross_count = 0
    cross_count_ms = 0
    
    #是否开启第一次十字路口前加速
    if isFirstSlow:
        base_speed = low_speed
        cross_count_ms = 300
    else:
        base_speed = normal_speed
        cross_count_ms = 100

    while not isFinish:
        update_sensor_values() #更新传感器值

        if sensor_sum > cross_threshold: #如果传感器值总和超过阈值，认为越过线
            cross_count += 1
            base_speed=normal_speed
            cross_count_ms = 100

            if cross_count >= target_cross_c: #如果达到目标十字路口数量，停止电机并退出PID控制模式
                if backup_enabled:
                    await hardware.motor_backward_dual(0,2,45,45,100)
                await hardware.motor_stop(0)
                await hardware.motor_stop(2)
                isFinish = True
                break



            await asyncio.sleep_ms(100) #防止重复计数



        update_sensor_values() #更新传感器值
        error =  -3 * sensor_normalized[0]  + -1 * sensor_normalized[1] + 1 * sensor_normalized[2] + 3 * sensor_normalized[3]
        pid_output = pid_control(error, kp, ki, kd, lasterror)
        #根据pid_output调整电机速度
        left_speed = base_speed + pid_output
        right_speed = base_speed - pid_output
        await hardware.motor_forward(0, int(left_speed))
        await hardware.motor_forward(2, int(right_speed))
        # async with oled_lock:
        #     oled.clear()
        #     oled.show_by_line(f"E:{error:.2f}", 1, 1)
        #     oled.show_by_line(f"L:{int(left_speed)}", 2, 1)
        #     oled.show_by_line(f"R:{int(right_speed)}", 3, 1)
        #     oled.show_by_line(f"Cross Count:{cross_count}", 4, 1)
        #     oled.show_by_line(f"P:{kp},I:{ki},D:{kd}",5,1)
        #     oled.flush()
        await asyncio.sleep_ms(10) # ✅ 每20ms调整一次，给电机时间响应 
        lasterror = error
        update_sensor_values() #更新传感器值
        #await asyncio.sleep_ms(10) #每10ms计算一次PID输出
        if buttonB.is_pressed():
            await hardware.motor_stop(0)
            await hardware.motor_stop(2)
            async with oled_lock:
                oled.clear()
                oled.show_by_line(f"Exiting PID Mode", 1, 1)
                oled.flush()
                await asyncio.sleep_ms(1000) #显示退出信息1秒
                oled.clear()
                oled.flush()
            break #按下按钮B退出PID控制模式
        print(sensor_sum)        
        if sensor_sum < 1 and lost_line_mode: #如果传感器值总和小于1，并且丢失线模式开启，认为丢失线
            await hardware.motor_stop(0)
            await hardware.motor_stop(2)
            async with oled_lock:
                oled.clear()
                oled.show_by_line(f"Lost Line!", 1, 1)
                oled.flush()
                await asyncio.sleep_ms(1000) #显示越过线信息1秒
                oled.clear()
                oled.flush()
            break #如果传感器值总和超过阈值，认为越过线，停止电机并退出PID控制模式



        
#十字路口转向任务
#1表示右转，-1表示左转
async def cross_turn_task(Direction:int,speed = 45,delay_ms = 700,forward_time_ms = 100):
    """
    十字路口转向任务
    1表示右转，-1表示左转
    """
    async with oled_lock:
        oled.clear()
        oled.show_by_line(f"Cross Turn: {'Right' if Direction == 1 else 'Left'}", 1, 1)
        oled.flush()
    beep.on()
    await asyncio.sleep_ms(50)
    beep.off()
    await hardware.motor_forward_dual(0,2, speed , speed, forward_time_ms) #先直行一段时间，确保完全进入十字路口  
    await asyncio.sleep_ms(delay_ms)
    await hardware.motor_forward_dual(0,2, speed * Direction, speed * (-Direction)) #执行转向
    await asyncio.sleep_ms(delay_ms) #转向延迟时间
    while True:
        update_sensor_values() #更新传感器值
        print(f"L2+R1 Sum: {l2r1_sum}")
        if l2r1_sum > turn_threshold: #l2和r1传感器值总和超过阈值，认为过线
            await hardware.motor_stop(0)
            await hardware.motor_stop(2)
            print("Turn Completed")
            break





#舵机复位
async def servo_reset_task():
    await hardware.set_servo(0,-10)
    await asyncio.sleep_ms(200)
    await hardware.set_servo(2,0)


#板载LED复位
async def board_led_reset_task():
    for i in range(3):
        set_board_led(i,"black")
    pass


#扫描方块
async def scan_block_task():
    global scan_block_count,curColor,chineseColor
    scan_block_count += 1
    colorValue = 0

    await hardware.motor_backward_dual(0,2,duration=250)#开始前先后退
    await hardware.set_servo(2,45)#旋转机械臂
    await asyncio.sleep_ms(300)
    await hardware.set_servo(0,39)#闭合机械臂
    await asyncio.sleep_ms(500)
    await servo_reset_task()    #复位
    sentry.VisionBegin(sentry.sentry2_vision_e.kVisionColor)#开启摄像头颜色识别
    await asyncio.sleep_ms(1000)
    if sentry.GetValue(sentry.sentry2_vision_e.kVisionColor, sentry.sentry_obj_info_e.kStatus) > 0:
        oled.clear()
        colorValue = sentry.GetValue(sentry.sentry2_vision_e.kVisionColor, sentry.sentry_obj_info_e.kLabel, 1)
        if colorValue == 1:
            curColor[scan_block_count] = 'black'
            chineseColor[scan_block_count] = '黑'
        elif colorValue == 2:
            curColor[scan_block_count] = 'white'
            chineseColor[scan_block_count] = '白'
        elif colorValue == 3:
            curColor[scan_block_count] = 'red'
            chineseColor[scan_block_count] = '红'
        elif colorValue == 4:
            curColor[scan_block_count] = 'green'
            chineseColor[scan_block_count] = '绿'
        elif colorValue == 5:
            curColor[scan_block_count] = 'blue'
            chineseColor[scan_block_count] = '蓝'
        elif colorValue == 6:
            curColor[scan_block_count] = 'yellow'
            chineseColor[scan_block_count] = '黄'
        elif colorValue == 0:
            curColor[scan_block_count] = 'unknown'
            chineseColor[scan_block_count] = '未知'
        await asyncio.sleep_ms(700)
        # print(f"颜色1：{chineseColor[1]}")
        # print(f"颜色2：{chineseColor[2]}")
        # print(f"颜色3：{chineseColor[3]}")

    await asyncio.sleep_ms(1)
    if colorValue in (3, 4, 5, 6):#如果结果是红绿蓝黄
        print (curColor[scan_block_count])
        set_board_led(scan_block_count - 1, curColor[scan_block_count])
    
        async with oled_lock:
            oled.clear()
            for i in range(1,4):
                oled.show_by_line(f"{detected_items[i]}:{chineseColor[i]}",i)
            oled.flush()
    await hardware.motor_forward_dual(0,2,duration=100)#结束后前进
    
# 抓取方块任务（用机械臂/夹爪抓取方块）
async def grab_block_task(spin_times:int,action:str):
    """
        使用机械臂抓取方块
        spin_times:旋转次数
        action:活动 grab抓取 release释放 spin原地旋转
    """
    if action == 'spin':
        for i in range(spin_times):
            await hardware.set_servo(0,20)#抓取
            await asyncio.sleep_ms(200)
            await hardware.set_servo(2,45)#旋转
            await asyncio.sleep_ms(300)
            await servo_reset_task()#复位
            await asyncio.sleep_ms(300)
    elif action == "grab":

        pass

        


        



#屏幕刷新任务
async def flush_oled_task():
    while True:
        async with oled_lock:
            oled.flush() 
        await asyncio.sleep_ms(700) #每700ms刷新一次OLED显示


#-------------------------任务函数-------------------------#














#定义异步主函数
#-------------------------主函数-------------------------#
_tasks = []
async def main():
    async with oled_lock:
        oled.show("Welcome to CarCar v2!")
    await asyncio.sleep_ms(1000) #显示欢迎信息1秒
    print("Welcome to CarCar v2!")
    #开始前复位舵机
    await servo_reset_task()
    #复位板载LED
    await board_led_reset_task()
    #初始化摄像头
    sentry.begin(I2C(1,freq=400000)) 

    
    while True:
        global scan_block_count,curColor,chineseColor
        await menu_task()
        if mode_index == 0:
            await debug_task()
        elif mode_index == 1:
            scan_block_count = 0
            curColor = [''] * 4  
            chineseColor = [''] * 4
            await board_led_reset_task()#重置化LED

            await pid_control_task(1) #PID控制模式，目标是通过1个十字路口
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await cross_turn_task(-1) #十字路口左转任务
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await pid_control_task(5,isFirstSlow=True,normal_speed=60,low_speed=45) #PID控制模式，目标是通过5个十字路口
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await scan_block_task()#扫描方块
            

            await cross_turn_task(1) #十字路口右转任务
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await pid_control_task(2,isFirstSlow=True,normal_speed=50,low_speed=45) #PID控制模式，目标是通过2个十字路口
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await cross_turn_task(-1) #十字路口左转任务
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await scan_block_task()#扫描方块
 

            await cross_turn_task(1) #十字路口右转任务
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await pid_control_task(2,isFirstSlow=True,normal_speed=50,low_speed=45) #PID控制模式，目标是通过2个十字路口
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

        
            await cross_turn_task(-1) #十字路口左转任务
            await asyncio.sleep_ms(100) #两次任务之间的短暂延时

            await scan_block_task()#扫描方块


        elif mode_index == 2:
            await hardware.reset_motor_encoder_value(0)
        elif mode_index == 3:
            await show_encoder_value_task()
        elif mode_index == 4:
            await grab_block_task(3)
        await asyncio.sleep_ms(100) #主循环保持运行，等待菜单任务完成

#-------------------------主函数-------------------------#






#执行异步任务
#--------------------------------------------------#
_tasks.append(main())
_tasks.append(flush_oled_task())
asyncio.run(asyncio.gather(*_tasks))
#--------------------------------------------------#