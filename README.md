# Project Rewind

Project Rewind is a physical, Raspberry Pi 5 rhythm game project by Ellis Nguyen and Noah Ojerio.

![Title Photo](img/pr-rewind.JPG)

## Circuit

|Component Name| Quantity |
|--|--|
| 2x16 LCD Display |1  |
|ADS 1115 Analog to Digital Converter|1|
|LED|4|
|Resistor (330 Ohm)|6|
|Resistor (10 kOhm)|1| 
|Resistor (1 kOhm)|1|
|Button|1|
|Joystick (5 pin)|1|

![Circuit Diagram](img/Circuit.png)
Here, the Adafruit ADS 1115 is labeled as "ADC"

## Installing and Executing

1. Clone the repo
2. Create a python virtual environment
3. 
    ```python -m venv env```
4. Start the virtual environment and download requirements
5. 
    ```source path/to/env/bin/activate```
    
    In Project-Rewind/pr-rewind/
   
    ```pip install -r requirements.txt```
6. Execute the package
7. 
    ```python -m pr-rewind```
    
    You can select a level with the ```-l ``` and ```level``` flag
   
    ```python -m pr-rewind -l path/to/level.csv```

    You can change the speed with the ```-s``` and ```speed``` flag
   
    ```python -m pr-rewind -s 0.3```

## How to Play

This game can be difficult to play for the first time, especially if you don't know how it works. A good way to start is by launching level 1, which can be found in ```Project-Rewind/pr-rewind/levels/level1.csv```, at 0.5 speed.

The joystick is used to move your character, which allows you to hit a note that is in the same row. There is no penalty for holding down the stick, so try keeping it pressed in the same direction, moving it only when you need to.

Press the button when you want to register a hit. A hit is registered when you character is on the same row, and the note is on the line. You know when you hit the note when the yellow led blinks. A small tip: try to hit the note right when it would be on the same character the line is.

Screen at button press
``` 
o|*  *     
 |  *     * Missed note
```

``` 
o|  *     
 | *     * Note passed and hit
```

You may notice that if you let notes pass (bleed notes) or miss-time a button press, one LED turns off. This is your health bar. It signifies the number of lives you have. When you bleed or miss notes, you lose a life. You can regain a life by hitting a ```+``` note. There is no penalty for missing a ```+``` note. When all 3 lives are gone, you lose.

## Creating a Level

Creating a level is simple. In a blank csv file, you can simply type ```0, 1, or 2``` to place ```blank spaces, notes, and health notes``` respectively. There are only 2 rows of this display, so you can only create 2 rows of notes. You can play this level by selecting using the ```-l``` flag.

IMPORTANT: There cannot be 2 notes in the same column and rows must be the same length.
