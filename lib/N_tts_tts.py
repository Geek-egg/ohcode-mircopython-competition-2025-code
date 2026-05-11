from openbrother import charcode
from machine import UART
import time
cov = charcode()
class Tts:
    def __init__(self, rx=14, tx=13, rate=115200):
        self.uart = UART(2,baudrate=115200, bits=8, parity=None, stop=1)
    def speak(self, text):
        time.sleep_ms(200)
        s_data = [0XFD,0X00,0X01,0X21]
        sign = self.uart.write(bytearray(s_data))
        if sign == 4:
            text_bytes = cov.utf8_to_gbk(text)
            num = 2 + len(text_bytes)
            low_byte = num & 0xFF
            high_byte = (num >> 8) & 0xFF
            data = bytearray([0XFD, high_byte, low_byte, 0X01, 0X01]) + text_bytes
            self.uart.write(data)
        else:
            pass
    def stop(self):
        time.sleep_ms(200)
        self.uart.write(bytearray([0XFD, 0X00, 0X01, 0X02]))
    def pause(self):
        time.sleep_ms(200)
        self.uart.write(bytearray([0XFD, 0X00, 0X01, 0X03]))
    # def play_ringtone(self, num):
    #     time.sleep_ms(200)
    #     ring_list = [[0X72,0X69,0X6E,0X67,0X5F,0X31],[0X72,0X69,0X6E,0X67,0X5F,0X32],[0X72,0X69,0X6E,0X67,0X5F,0X33],[0X72,0X69,0X6E,0X67,0X5F,0X34],[0X72,0X69,0X6E,0X67,0X5F,0X35]]
    #     num = max(0, min(num - 1, 4))
    #     self.uart.write(bytearray(ring_list[num]))



