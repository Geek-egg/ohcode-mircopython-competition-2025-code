# Date: 2025-03-02
# Description: 双足机器人驱动库
# Version: 1.0

from machine import  UART
import time

headData = 0x5500
tailData = 0x00AA
headDataH = (headData >> 8) & 0xff
headDataL = (headData >> 0) & 0xff
tailDataH = (tailData >> 8) & 0xff
tailDataL = (tailData >> 0) & 0xff

class BIP_ROBOT:
    def __init__(self):
        self.uart = UART(2, baudrate=115200, parity=None, stop=1, bits=8)
        self.return_standing()
    def write_command(self, length, addr, data, wait):
        commands_buffer = bytearray(length)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = length
        commands_buffer[3] = 0x00
        commands_buffer[4] = addr
        commands_buffer[5] = data
        commands_buffer[6] = ~(length + 0x00 + addr + data) & 0xff
        commands_buffer[7] = tailDataH
        commands_buffer[8] = tailDataL
        self.uart.write(commands_buffer)
        time.sleep(wait / 1000)
    def write_three_command(self, length, addr, data0, data1, data2, wait):
        commands_buffer = bytearray(length)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = length
        commands_buffer[3] = 0x00
        commands_buffer[4] = addr
        commands_buffer[5] = data0
        commands_buffer[6] = data1
        commands_buffer[7] = data2
        commands_buffer[8] = ~(length + 0x00 + addr + data0 + data1 + data2) & 0xff
        commands_buffer[9] = tailDataH
        commands_buffer[10] = tailDataL
        self.uart.write(commands_buffer)
        time.sleep(wait / 1000)
    def write_str_command(self, length, strlen, addr, string, wait):
        errordata = 0
        commands_buffer = bytearray(length)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = length
        commands_buffer[3] = 0x00
        commands_buffer[4] = addr
        for i in range(strlen):
            commands_buffer[5 + i] = ord(string[i])
            errordata += ord(string[i])
        commands_buffer[5 + strlen] = ~(length + 0x00 + addr + errordata) & 0xff
        commands_buffer[6 + strlen] = tailDataH
        commands_buffer[7 + strlen] = tailDataL
        self.uart.write(commands_buffer)
        time.sleep(wait / 1000)
    def read_command_one_data(self, length, addr, readlen, wait):
        commands_buffer = bytearray(length)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = length
        commands_buffer[3] = 0x02
        commands_buffer[4] = addr
        commands_buffer[5] = readlen
        commands_buffer[6] = ~(length + 0x02 + addr + readlen) & 0xff
        commands_buffer[7] = tailDataH
        commands_buffer[8] = tailDataL
        self.uart.write(commands_buffer)
        time.sleep_ms(100)
        read_data_buffer = self.uart.read(9)
        try:
            return read_data_buffer[5]
        except:
            print('双足机器人未开启或电量不足')
    def read_double_command_one_data(self, length, addr, readlen, wait):
        commands_buffer = bytearray(length)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = length
        commands_buffer[3] = 0x02
        commands_buffer[4] = addr
        commands_buffer[5] = readlen
        commands_buffer[6] = ~(length + 0x02 + addr + readlen) & 0xff
        commands_buffer[7] = tailDataH
        commands_buffer[8] = tailDataL
        self.uart.write(commands_buffer)
        time.sleep_ms(100)
        read_data_buffer = self.uart.read(10)
        try:
            return (read_data_buffer[5] << 8) | read_data_buffer[6]
        except:
            print('双足机器人未开启或电量不足')
    def return_standing(self):
        status = self.read_command_one_data(0x09, 0x02, 0x01, 0)
        if status == 0x00:
            return
        self.write_command(0x09, 0x3E, 0xFF, 1000)
    def performance_mode(self, mode):
        length = 0x09
        addr = 0x03
        data, wait = 0, 1000
        if mode == 'Normal':
            data = 0x00
        elif mode == 'Cyclical1':
            data = 0x01
        elif mode == 'Cyclical2':
            data = 0x02
        self.write_command(length, addr, data, wait)
    def set_bluetooth(self, string):
        length = len(string) + 8
        addr = 0x13
        wait = 100
        self.write_str_command(length, len(string), addr, string, wait)

    def battery_status(self):
        length = 0x09
        addr = 0x01
        readlen = 0x01
        wait = 0
        battery = self.read_command_one_data(length, addr, readlen, wait)
        while battery == 0x01:
            battery = self.read_command_one_data(length, addr, readlen, wait)
        return battery

    def get_version(self):
        commands_buffer = bytearray(9)
        commands_buffer[0] = headDataH
        commands_buffer[1] = headDataL
        commands_buffer[2] = 0x09
        commands_buffer[3] = 0x02
        commands_buffer[4] = 0x07
        commands_buffer[5] = 0x00
        commands_buffer[6] = 0xED
        commands_buffer[7] = tailDataH
        commands_buffer[8] = tailDataL
        self.uart.write(commands_buffer)
        read_data_buffer = self.uart.read(18)
        version = ''.join(chr(b) for b in read_data_buffer[5:10])
        return version

    def set_led_mode(self, num, color):
        length = 0x0B
        wait = 100
        data = color
        if num == 'All':
            for addr in [0x69, 0x6A, 0x6B, 0x6C]:
                self.write_three_command(length, addr, (data >> 16) & 0xff, (data >> 8) & 0xff, data & 0xff, wait)
        else:
            addr = { 'One': 0x69, 'Two': 0x6A, 'Three': 0x6B, 'Four': 0x6C }.get(num)
            self.write_three_command(length, addr, (data >> 16) & 0xff, (data >> 8) & 0xff, data & 0xff, wait)

    def set_rgb_value(self, r, g, b):
        return (((r << 16) & 0xff0000) | ((g << 8) & 0xff00) | (b & 0xff))

    def set_balance_mode(self, val):
        length = 0x09
        addr = 0x61
        data = 0x01 if val == 'On' else 0x00
        wait = 100
        self.write_command(length, addr, data, wait)

    def read_angle(self, val):
        length = 0x09
        addr = {'Pitch': 0x67, 'Roll': 0x66, 'Yaw': 0x68}.get(val)
        data = 0x02
        wait = 100
        return self.read_double_command_one_data(length, addr, data, wait)

    def set_height(self, high):
        length = 0x09
        addr = 0x35
        data = int((high + 20) * 255 / 40)
        wait = 100
        self.write_command(length, addr, data, wait)

    def set_angle(self, angle):
        length = 0x09
        addr = 0x36
        data = int((angle + 100) * 255 / 200)
        wait = 100
        self.write_command(length, addr, data, wait)

    def move_rider(self, direction, speed, tt):
        length = 0x09
        addr = 0x30
        speed = speed if direction == 'Forward' else -speed
        data = int((speed + 100) * 255 / 200)
        wait = tt * 1000
        self.write_command(length, addr, data, wait)
        self.write_command(length, addr, 0, 100)

    def rotate_rider(self, direction, speed, tt):
        length = 0x09
        addr = 0x32
        speed = speed if direction == 'Cw' else -speed
        data = int((speed + 100) * 255 / 200)
        wait = tt * 1000
        self.write_command(length, addr, data, wait)
        self.write_command(length, addr, 0, 100)

    def squatting_by_time(self,tt):
        len = 0x09
        addr = 0x82
        tt = 4 - tt
        data = int(self.map_value(tt, 0, 2, 1, 255))
        wait = 1000
        self.write_command(len, addr, data, wait)

    def shuffling_by_time(self,tt):
        len = 0x09
        addr = 0x39
        tt = 4 - tt
        data = int(self.map_value(tt, 0, 2, 1, 255))
        wait = 1000
        self.write_command(len, addr, data, wait)

    def execute_actions(self, state):
        len = 0x09
        addr = 0x3E
        if state == 'playPendulum':
            data = 0x01
            wait = 3000
        elif state == 'AdvanceAndRetreat':
            data = 0x03
            wait = 4000
        elif state == 'upsAndDowns':
            data = 0x02
            wait = 3000
        elif state == 'TetragonalSnake':
            data = 0x04
            wait = 4000
        elif state == 'LiftRotation':
            data = 0x05
            wait = 6000
        elif state == 'CircularSloshing':
            data = 0x06
            wait = 5000

        self.write_command(len, addr, data, wait)

    def map_value(self, value, in_min, in_max, out_min, out_max):
        return int((value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


