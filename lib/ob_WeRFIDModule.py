import openbrother
# 关闭openbrother库的调试信息输出
openbrother.osdebug(0)

from openbrother import weonewire
from machine import Pin
import time

class ob_WeRFIDModule:
    def __init__(self, port):
        """
        初始化 WeRFIDModule 类，设置通信端口并重置硬件。

        :param port: 硬件通信端口号
        """
        self.port = port
        # 初始化单总线对象
        self.ow = weonewire(Pin(port))
        self.clear_uid()  # 清空 UID
        self.previous_uid = [0, 0, 0, 0]  # 上一次读取的 UID
        self.read_retry_count = 0  # 读卡重试计数器（防抖）

    def start_read_one(self):
        """
        单次读取模式，检测卡片变化。
        通过比较新旧卡 UID 判断是否为新卡，支持去抖处理。
        """
        status, current_uid = self.read_card_data()  # 读取当前卡片数据

        if status == 1:  # 检测到卡片
            if self.is_valid_uid(current_uid):
                if self.is_new_card(current_uid) or self.read_retry_count > 2:
                    self.set_uid(current_uid)  # 更新当前 UID
                    self.save_previous_uid(current_uid)  # 保存上一次 UID
                    self.read_retry_count = 0  # 重置重试计数器
                else:
                    self.clear_uid()  # 相同卡片不更新
            self.read_retry_count = max(0, self.read_retry_count - 1)  # 减少重试计数
        elif status == 2:  # 未检测到卡片
            self.read_retry_count += 1
            self.clear_uid()
        else:
            self.clear_uid()  # 异常状态处理

    def start_read_while(self):
        """
        连续读取模式，直接返回当前检测到的卡片。
        """
        status, current_uid = self.read_card_data()  # 读取当前卡片数据

        if status == 1 and self.is_valid_uid(current_uid):
            self.set_uid(current_uid)  # 更新当前 UID
        else:
            self.clear_uid()

    def read_card_data(self):
        """
        发送读卡命令并获取数据。

        :return: (status, uid) 元组，status为状态码，uid为4字节UID列表
                 如果通信失败，返回 (0, [0,0,0,0])
        """
        try:
            # 发送读取命令并获取数据
            if self.ow.reset() != 0:
                return 0, [0, 0, 0, 0]  # 通信失败

            self.ow.writebyte(0x02)  # 发送读卡指令
            self.ow.respond()  # 等待设备响应

            # 读取状态码和4字节UID
            status = self.ow.readbyte()
            uid = []
            for _ in range(4):
                uid.append(self.ow.readbyte())

            return status, uid

        except Exception as e:
            print("读卡错误:", e)
            return 0, [0, 0, 0, 0]  # 发生异常时返回错误状态

    def is_valid_uid(self, uid):
        """
        检查是否为有效 UID（非全零）。

        :param uid: UID 列表
        :return: 是否有效
        """
        return any(uid)

    def is_new_card(self, uid):
        """
        判断是否为新卡片。

        :param uid: 当前 UID
        :return: 是否为新卡片
        """
        return uid != self.previous_uid

    def clear_uid(self):
        """
        清空当前 UID。
        """
        self.uid = [0, 0, 0, 0]

    def set_uid(self, uid):
        """
        设置当前 UID。

        :param uid: 新的 UID
        """
        self.uid = uid

    def save_previous_uid(self, uid):
        """
        保存上一次的 UID。

        :param uid: 当前 UID
        """
        self.previous_uid = uid

    def get_uid(self):
        """
        获取组合后的 32 位 UID。

        :return: 32 位整数形式的 UID
        """
        return (
            (self.uid[0] << 24) | (self.uid[1] << 16) | (self.uid[2] << 8) | self.uid[3]
        )

    def get_uid_string(self):
        """
        获取格式化字符串形式的 UID。

        :return: 字符串形式的 UID
        """
        return ":".join(map(str, self.uid))
