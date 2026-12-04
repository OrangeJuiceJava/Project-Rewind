#!/usr/bin/env python
# coding: utf-8

# In[3]:


'''Reads a rhythm game level file and exposes the notes as two lists, 
one for each row of the 16x2 LCD.

Level file format:
-Two data line: line 1 is the top LCD row, line 2 is the bottom row
-1 = a note, 0 = empty space
-Cells can be comma separated (0, 1, 0, 0, 1) or written as one string (01001)
-Blank lines and lines starting with # are ignored'''

import csv
class LevelReader:
    #Initialize variables representing the file name, and the rows of the LCD
    def __init__(self, filename):
        self.filename = filename
        self.row1 = [] #Top LCD row
        self.row2 = [] #Bottom LCD row
        self.load()

    #Reads the CSV file and fills self.row1 and self.row2
    def load(self):
        lines = []
        with open(self.filename, newline='') as f:
            for raw in csv.reader(f):
                #Skip blank lines and comment lines
                if not raw or not ''.join(raw).strip():
                    continue
                if raw[0].strip().startswith('#'):
                    continue
                lines.append([cell.strip() for cell in raw]) #Fills each row as it reads along each row of the CSV file

        #Returns an Error if the CSV file does not have exactly 2 lines of data
        if len(lines) != 2:
            raise ValueError(f"{self.filename}: expected 2 rows of notes, found {len(lines)}")

        self.row1 = self._parse_row(lines[0], 1)
        self.row2 = self._parse_row(lines[1], 2)

        #Returns an Error is the length of each row in the CSV file are not equal
        #Both rows in the CSV file must be the same length
        if len(self.row1) != len(self.row2):
            raise ValueError(f"{self.filename}: row 1 has {len(self.row1)} columns "
                             f"but row 2 has {len(self.row2)}")

    #Allow "01001" written as one string instead of "0, 1, 0, 0, 1"
    def _parse_row(self, cells, row_number):
        if len(cells) == 1 and len(cells[0]) > 1:
            cells = list(cells[0])

        row = []
        #Iterates and tracks the position of each value in each row of the CSV file
        for i, cell in enumerate(cells):
            #Returns an Error if the CSV file contains anything not a 0, 1, or 2
            if cell not in ('0', '1', '2'):
                raise ValueError(f"{self.filename}: row {row_number}, column {i + 1} "
                                 f"has '{cell}' (only 0, 1, or 2 allowed)")
            row.append(int(cell))
        return row

    #Return the two lists as (row1, row2)
    def get_rows(self):
        return self.row1, self.row2

    #Number of columns in the level
    def __len__(self):
        return len(self.row1)

if __name__ == '__main__':
    level = LevelReader("level1.csv")
    top, bottom = level.get_rows()
    print(f"Columns: {len(level)}")
    print("Row 1:", top)
    print("Row 2:", bottom)