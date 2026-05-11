class HT16K33:
    HT16K33_GENERIC_DISPLAY_ON = 0x81
    HT16K33_GENERIC_DISPLAY_OFF = 0x80
    HT16K33_GENERIC_SYSTEM_ON = 0x21
    HT16K33_GENERIC_SYSTEM_OFF = 0x20
    HT16K33_GENERIC_DISPLAY_ADDRESS = 0x00
    HT16K33_GENERIC_CMD_BRIGHTNESS = 0xE0
    HT16K33_GENERIC_CMD_BLINK = 0x81
    i2c = None
    address = 0
    brightness = 15
    flash_rate = 0
    def __init__(self, i2c, i2c_address):
        
        self.i2c = i2c
        self.address = i2c_address
        self.power_on()
    def set_blink_rate(self, rate=0):
        allowed_rates = (0, 2, 1, 0.5)
        
        self.blink_rate = allowed_rates.index(rate) & 0x03
        self._write_cmd(self.HT16K33_GENERIC_CMD_BLINK | self.blink_rate << 1)

    def set_brightness(self, brightness=15):
        if brightness < 0 or brightness > 15: brightness = 15
        self.brightness = brightness
        self._write_cmd(self.HT16K33_GENERIC_CMD_BRIGHTNESS | brightness)

    def draw(self):
        self._render()

    def update(self):
        self._render()

    def clear(self):

        for i in range(0, len(self.buffer)): self.buffer[i] = 0x00
        return self

    def power_on(self):
        self._write_cmd(self.HT16K33_GENERIC_SYSTEM_ON)
        self._write_cmd(self.HT16K33_GENERIC_DISPLAY_ON)

    def power_off(self):
        self._write_cmd(self.HT16K33_GENERIC_DISPLAY_OFF)
        self._write_cmd(self.HT16K33_GENERIC_SYSTEM_OFF)

    def _render(self):
        buffer = bytearray(len(self.buffer) + 1)
        buffer[1:] = self.buffer
        buffer[0] = 0x00
        self.i2c.writeto(self.address, bytes(buffer))

    def _write_cmd(self, byte):
        self.i2c.writeto(self.address, bytes([byte]))
class HT16K33Segment(HT16K33):
    HT16K33_SEGMENT_COLON_ROW = 0x04
    HT16K33_SEGMENT_MINUS_CHAR = 0x10
    HT16K33_SEGMENT_DEGREE_CHAR = 0x11
    HT16K33_SEGMENT_SPACE_CHAR = 0x12
    POS = (0, 2, 6, 8)
    CHARSET = const((
        0x3F,  # 0    
        0x06,  # 1
        0x5B,  # 2
        0x4F,  # 3
        0x66,  # 4
        0x6D,  # 5
        0x7D,  # 6 
        0x07,  # 7  
        0x7F,  # 8   
        0x6F,  # 9
        0x77,  # A  
        0x7C,  # b   
        0x39,  # C
        0x5E,  # d
        0x79,  # e 
        0x71,  # F
    ))
    
    def __init__(self, i2c, i2c_address=0x70):
        self.buffer = bytearray(16)
        self.is_rotated = False
        self.use_uppercase = False
        self.charset = self.CHARSET

        super(HT16K33Segment, self).__init__(i2c, i2c_address)

    def set_colon(self, is_set=True):
        self.buffer[self.HT16K33_SEGMENT_COLON_ROW] = 0x02 if is_set is True else 0x00
        self.update()
    def set_number(self, number, digit=0, has_dot=False):
        

        self.set_character(str(number), digit, has_dot)
        self.update()
    def set_character(self, char, digit=0, has_dot=False):
    
        
        char_val = 0xFF
        if char == 'deg':
            char_val = self.HT16K33_SEGMENT_DEGREE_CHAR
        elif char == '-':
            char_val = self.HT16K33_SEGMENT_MINUS_CHAR
        elif char == ' ':
            char_val = self.HT16K33_SEGMENT_SPACE_CHAR
        elif char in 'abcdef':
            char_val = ord(char) - 87
        elif char in '0123456789':
            char_val = ord(char) - 48
        

        self.buffer[self.POS[digit]] = self.charset[char_val]
        if has_dot is True: self.buffer[self.POS[digit]] |= 0x80
        return self
    def set_show_num(self, num):
        
        if num < 0:
            self.__dat(0, 0x40)
            num = -num
        else:
            self.set_number((num // 1000) % 10)
        self.set_number(num % 10, 3)
        self.set_number((num // 10) % 10, 2)
        self.set_number((num // 100) % 10, 1)
        self.update()
    def set_show_dot(self, num):
        self.buffer[self.POS[num]] |= 0x80
        self.update()
