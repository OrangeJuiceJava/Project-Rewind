from . import lcdDisplay as lcd
import gpiozero as GPIO
import time
from . import joystick
from . import constants as con
from threading import Timer

row1 = ["","|"]
row2 = ["","|"]
msg1 = ""
msg2 = ""
position = 0
hit = False
hitpos = 0
lvl_r1 = []
lvl_r2 = []
start = 0
end = 14
is_running = True
curr_note = ()
temp_note = ()
hurt_note = ()
lives = 3
speed = 0.4
invincible = False

btn = GPIO.Button(con.BTN, bounce_time = 0.05)
gled = GPIO.LED(con.GLED)
yled = GPIO.LED(con.YLED)
rled = GPIO.LED(con.RLED)
wled = GPIO.LED(con.WLED)

rled.on()
gled.on()
yled.on()

def load(r1,r2):
    global lvl_r1
    global lvl_r2

    lvl_r1 = r1
    lvl_r2 = r2

    for i in range(len(lvl_r1)):
        if lvl_r1[i] == 0:
            lvl_r1[i] = " "
        if lvl_r1[i] == 1:
            lvl_r1[i] = "*"
        if lvl_r1[i] == 2:
            lvl_r1[i] = "+"
    for j in range(len(lvl_r2)):
            if lvl_r2[j] == 0:
                lvl_r2[j] = " "
            if lvl_r2[j] == 1:
                lvl_r2[j] = "*"
            if lvl_r2[j] == 2:
                lvl_r2[j] = "+"

def countdown():
    lcd.lcd_message(1,"Ready?")
    lcd.lcd_message(2, "    ")
    time.sleep(0.8)
    lcd.lcd_message(2,"3")
    time.sleep(0.8)
    lcd.lcd_message(2,"2")
    time.sleep(0.8)
    lcd.lcd_message(2,"1")
    time.sleep(0.8)

def char_pos(pos):
    global position
    global row1
    global row2
    if is_running:
        position = pos
        if pos == 1:
            if hit and hitpos == 1:
                row1[0] = "X"
            else:
                row1[0] = "o"
            row2[0] = " "
        elif pos == 2:
            if hit and hitpos == 2:
                row2[0] = "X"
            else:
                row2[0] = "o"
            row1[0] = " "
        else:
            row1[0]= " "
            row2[0]= " "

def msg():
    if is_running:
        global msg1
        global msg2
        msg1 = ""
        msg2 = ""
        for i in row1:
            msg1 += str(i)
        for j in row2:
            msg2 += str(j)

def button_pressed():
    global hit
    global hitpos
    global lives
    global hurt_note
    global invincible
    hit = True
    hitpos = position
    if "*" in curr_note and position == curr_note.index("*")+1:
        wled.on()
        hurt_note = ()
    elif "+" in curr_note and position == curr_note.index("+")+1:
        wled.on()
        if lives < 3:
            lives +=1
    else:
        if not invincible:
            lives -=1
            grace_period()
    update_led()
    hit_delay()


def monitor_button():
    if is_running:
        btn.when_pressed = button_pressed

def hurt():
    global lives
    global hurt_note
    time.sleep(speed)
    if "*" in hurt_note:
        if not invincible:
            lives -=1
            grace_period()
        hurt_note = ()
        update_led()

def grace_period():
    global invincible
    if not invincible:
        invincible = True
        Timer(speed,grace_period).start()
    else:
        invincible = False
    

def hit_delay():
    time.sleep(0.3)
    global hit
    hit = False
    wled.off()


def update_led():
    if lives == 3:
        gled.on()
        rled.on()
        yled.on()
    if lives == 2:
        gled.off()
        yled.on()
        rled.on()
    if lives == 1:
        gled.off()
        yled.off()
        rled.on()
    if lives == 0:
        game_over()

def send():
    if is_running:
        lcd.lcd_message(1,msg1)
        lcd.lcd_message(2,msg2)

def scroll():
    global start
    global end
    global row1
    global row2
    global curr_note
    global temp_note
    global hurt_note
    curr_note = temp_note
    hurt()
    if is_running:

        if end-start != 14:
            row1[2:]=lvl_r1[start:]
            row1 += lvl_r1[0:end]
            row2[2:]=lvl_r2[start:]
            row2 += lvl_r2[0:end]
        else:
            row1[2:] = lvl_r1[start:end]
            row2[2:] = lvl_r2[start:end]

        end +=1
        start +=1
        if end == len(lvl_r1):
            end = 0
        if start == len(lvl_r1):
            start = 0
        temp_note = (row1[2],row2[2])
        hurt_note = curr_note
        Timer(speed, scroll).start()

def game_over():
    global is_running
    rled.off()
    yled.off()
    gled.off()
    is_running = False
    time.sleep(0.2)
    lcd.lcd_message(1,"                ")
    lcd.lcd_message(2,"                ")
    time.sleep(0.2)
    lcd.lcd_message(1,"GAME OVER")
    lcd.lcd_message(2,"FUCK YOU")

def stop():
    global is_running
    is_running =False
    btn.close()
    rled.close()
    yled.close()
    gled.close()
    wled.close()