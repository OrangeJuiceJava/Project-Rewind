#   Authored by Ellis Nguyen
#   12/2/26
#   This module keeps track of the basic game logic and displays all the game information to the user.

from . import lcdDisplay as lcd
import gpiozero as GPIO
import time
from . import joystick
from . import constants as con
from threading import Timer

#   These variables relate to how the message is sent to the LCD Screen
#   We have the row lists comprise of the elements of the message in each index.
#   We mostly chose to use lists for this to have easier compatibility with csv files, which we knew we wanted to use.
#   row1 and row2 to are what we use to make changes to what we want to be displayed. msg1 and msg2 is what is actually
#   sent to the display. The numbering 1 refers to the frist, or top, row of the lcd.
row1 = ["","|"]
row2 = ["","|"]
msg1 = ""
msg2 = ""

#   Variables pertaining to the character and hit registration.

position = 0                                    #   position of the character. 0,1, or 2. Decides which row. 0 is no row. We need this varaible bc we can't access the variables from joystick.py
hit = False                                     #   Registers a hit when true
hitpos = 0                                      #   The location of the character when a hit was registered

lvl_r1 = []                                     #   Keeps track of the 14 level characters that can be shown for row 1. Same thing for lvl_r2
lvl_r2 = []
start = 0                                       #   Global integer to keep track of the start of the 14 character string of the level that will be displayed
end = 14                                        #   Keeps track of the end of the string
is_running = True                               #   When False, the game has ended and any messages sent to the LCD will be stopped
curr_note = ()                                  #   Keeps track of the notes (row1, row2) that are under the hit line
temp_note = ()                                  #   Keeps track of the next note that will be under the hit line. This will load ingto curr_note
hurt_note = ()                                  #   A note that has passed. If the tuple contains a * note, it will hurt the player later.

lives = 3                                       #   lives a player has
speed = 0.4                                     #   Default speed.
invincible = False                              #   Player cant take damage when True. Used to prevent 2 lives lost in the span of 1 note.


#   Instantiate LEDs and Button
btn = GPIO.Button(con.BTN, bounce_time = 0.05)

#lives LED
gled = GPIO.LED(con.GLED)
yled = GPIO.LED(con.YLED)
rled = GPIO.LED(con.RLED)

#   hit LED. was supposed to be white but I didn't have one and I left the name to be wled lol
wled = GPIO.LED(con.WLED)

rled.on()
gled.on()
yled.on()

def load(r1,r2):                        #   Takes the level path the user inputs from the argument parser and loads it into lvl_r1 and lvl_r2
    global lvl_r1
    global lvl_r2

    lvl_r1 = r1
    lvl_r2 = r2

    for i in range(len(lvl_r1)):        #These two loops convert the numbers into proper symbols for display. 0 is blank, 1 is note, 2 is health note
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

def countdown():                        #   Short countdown because people usually were not ready to play when I started the game. Not actually a full 4 seconds bc nobody has that much time.
    lcd.lcd_message(1,"Ready?")
    lcd.lcd_message(2, "    ")
    time.sleep(0.8)
    lcd.lcd_message(2,"3")
    time.sleep(0.8)
    lcd.lcd_message(2,"2")
    time.sleep(0.8)
    lcd.lcd_message(2,"1")
    time.sleep(0.8)

def char_pos(pos):                      #   Takes in the position info of the joystick and sets the position variable to the same value. Then, it displays the direction
                                        #   That the person is holding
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

def msg():                              #   Converts the row1 and row2 variables to sendable messages.
    if is_running:
        global msg1
        global msg2
        msg1 = ""
        msg2 = ""
        for i in row1:
            msg1 += str(i)
        for j in row2:
            msg2 += str(j)

def button_pressed():                   #   When button is pressed, we check to see if there is a note under the hit line. if it is, turn on wled and make sure hurt
    global hit                          #   note is empty. If it is a health note, it heals the player. if not, it hurts the player and sets a grace period for the user.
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


def monitor_button():                   #   When the button is pressed, and the game is running, do the button_pressed() func.
    if is_running:
        btn.when_pressed = button_pressed

def hurt():                             #   Hurts the player only if a note passed/bled
    global lives
    global hurt_note
    time.sleep(speed)                   #   Wait a little bit so that the period for a hurt note is one past the hit line. If we dont do this, it hurts the player
    if "*" in hurt_note:                #   too early
        if not invincible:
            lives -=1
            grace_period()
        hurt_note = ()
        update_led()

def grace_period():                     #   Makes the player immune to losing lives for a period equal to the speed. Prevents double lives lost on 1 note for missing and bleeding notes
    global invincible
    if not invincible:
        invincible = True
        Timer(speed,grace_period).start()
    else:
        invincible = False
    

def hit_delay():                        #   Ensures that the player cannot hold the button down nor spam it. Also makes returns hit and wled go back to its normal state.
    time.sleep(0.3)
    global hit
    hit = False
    wled.off()


def update_led():                       #   Updates the LED to represent the number of lives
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

def send():                             #   Sends the message to the LCD if the game is running.
    if is_running:
        lcd.lcd_message(1,msg1)
        lcd.lcd_message(2,msg2)

def scroll():                           #   scrolls the notes to the left on the display. Also runs functions and sets values when they should during the scrolling period
    global start                        #   Probably a bad idea to cram it all into the same function, but I wanted to ensure that the functions would not be
    global end                          #   Desynced with the scrolling.
    global row1
    global row2
    global curr_note
    global temp_note
    global hurt_note
    curr_note = temp_note
    hurt()                              #   Checks to see if damage needs to be done to the player
    if is_running:                      #   While the game is running, the notes scroll to the left

        if end-start != 14:             #   Checks to see if the start and end are within the lenth of the level. If it isn't, we can represent one frame 
            row1[2:]=lvl_r1[start:]     #   as the combination of the start->last index of the level and start of level->end. This way, the level loops
            row1 += lvl_r1[0:end]
            row2[2:]=lvl_r2[start:]
            row2 += lvl_r2[0:end]
        else:                           #   if not, we can represent the frame as one big appended list.
            row1[2:] = lvl_r1[start:end]
            row2[2:] = lvl_r2[start:end]

        end +=1                         #   Increments the start and end for the next time scroll is called
        start +=1
        if end == len(lvl_r1):          #   If any of the start or end indexes are outside the bounds of the level, we set it to the start. This is what
            end = 0                     #   allows us to loop the level
        if start == len(lvl_r1):
            start = 0
        temp_note = (row1[2],row2[2])   #   Loads the next note that will be loaded into curr_note. We need to keep track of this bc otherwide it'd disapear from row1 and row2
        hurt_note = curr_note           #   Loads curr_note into hurt note so that we can later check to see if the hurt note contains a *
        Timer(speed, scroll).start()    #   loop it!

def game_over():                        #   when all lives are lost this is called. Turns off the LCD and displays a game over message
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
    lcd.lcd_message(2,"          ")

def stop():                             #   Closes all GPIO pins and turns the scrolling off.
    global is_running
    is_running =False
    btn.close()
    rled.close()
    yled.close()
    gled.close()
    wled.close()