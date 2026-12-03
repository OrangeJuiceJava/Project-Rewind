#   Authored by Ellis Nguyen
#   12/2/26
#   Parses the arugment information and runs the game


import time
from . import joystick
from . import lcdDisplay as lcd
from . import game
from . import LevelReader as lvl
import gpiozero as GPIO
from argparse import ArgumentParser

def main():
    try:
        parser = ArgumentParser(description='Project Rewind Game')
        parser.add_argument('-l', '--level',
                            default='pr-rewind/levels/level1.csv',
                            action = 'store',
                            help='path/to/level')
        parser.add_argument('-s',
                            '--speed',
                            default = 0.4,
                            type = float,
                            action='store',
                            help="Set the speed of the game.")


        args = parser.parse_args()
        lcd.display_init()
        lr = lvl.LevelReader(args.level)
        game.speed = args.speed
        game.load(lr.row1,lr.row2)
        game.is_restarting = False
        js = joystick.Joystick()
        js.start()
        game.countdown()
        game.scroll()

        while True:
            game.char_pos(js.POS)
            game.monitor_button()
            game.msg()
            game.send()
    except KeyboardInterrupt:
        if js is not None:
            js.stop()
        game.stop()
        
    finally:
        time.sleep(1)
        lcd.lcd_cleanup()
        

if __name__ == "__main__":
    main()