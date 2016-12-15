import utils

if (utils.is_rpi_with_display_hat()):
    from dothat import lcd

class Display:
    has_display = False

    def __init__(self):
        self.has_display = utils.is_rpi_with_display_hat()
        if (self.has_display):
            lcd.clear()
            lcd.set_contrast(50)

    def display_line(self, line, string):
        if (not self.has_display):
            return

        if (len(string) > 16):
            print("Error with string length > 16")

        pos = int((16 - len(string)) / 2)
        if (line < 0):
            line = 0
        if (line > 2):
            line = 2

        lcd.set_cursor_position(pos, line)
        lcd.write(string)
