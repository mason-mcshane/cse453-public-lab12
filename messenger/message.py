########################################################################
# COMPONENT:
#    MESSAGE
# Author:
#    Br. Helfrich, Kyle Mueller, <your name here if you made a change>
# Summary: 
#    This class stores the notion of a message
########################################################################

import control

class Message:
    _id_next = 100

    def __init__(self, text, author, date, level):
        self._text = text
        self._author = author
        self._date = date
        self._level = level
        self._id = Message._id_next
        Message._id_next += 1
        self._empty = False

    def get_id(self):
        return self._id

    def get_level(self):
        return self._level

    def is_empty(self):
        return self._empty

    def display_properties(self):
        if not self._empty:
            print(f"\t[{self._id}] Message from {self._author} at {self._date} ({self._level.name.title()})")

    def display_text(self):
        print(f"\tMessage: {self._text}")

    def update_text(self, new_text):
        self._text = new_text

    def clear(self):
        self._text = "Empty"
        self._author = ""
        self._date = ""
        self._empty = True