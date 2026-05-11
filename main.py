

from ohcode import oled
from ohcode import button
from ohcode import beep

from mode import ModeManager

mode_manager = ModeManager()

import time
import asyncio




beep = beep()
buttonA = button(1)
buttonB = button(2)




mode_count =4
mode_index = 0
_tasks = []
async def main():
    global mode_index
    beep.on()
    await asyncio.sleep(0.5)
    beep.off()
    oled.show("car")

    while True:
        if buttonA.is_pressed():
            await asyncio.sleep(0.1)
            mode_index += 1
            if mode_index > mode_count:
                mode_index = 1
            oled.show(f"模式 {mode_index}")
        if buttonB.is_pressed():
            await asyncio.sleep(0.1)
            mode_manager.setMode(mode_index)

_tasks.append(main())
asyncio.run(asyncio.gather(*_tasks))
