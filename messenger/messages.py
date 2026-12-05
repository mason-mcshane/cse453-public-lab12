########################################################################
# COMPONENT:
#    MESSAGES
# Author:
#    Br. Helfrich, Kyle Mueller, <your name here if you made a change>
# Summary: 
#    This class stores the notion of a collection of messages
########################################################################

import control
import message


class Messages:
    def __init__(self, filename):
        self._messages = []
        self._read_messages(filename)

    def _find(self, id):
        for m in self._messages:
            if m.get_id() == id and not m.is_empty():
                return m
        return None

    def display(self, subject):
        for m in self._messages:
            if not m.is_empty() and control.can_read(subject, m.get_level()):
                m.display_properties()

    def show(self, id, subject):
        m = self._find(id)
        if m is not None and control.can_read(subject, m.get_level()):
            m.display_text()
            return True
        print("Access denied or message unavailable.")
        return False

    def update(self, id, text, subject):
        m = self._find(id)
        if m is not None and control.can_write(subject, m.get_level()):
            m.update_text(text)
            print("Message updated.")
            return True
        print("Access denied or message unavailable.")
        return False

    def remove(self, id, subject):
        m = self._find(id)
        if m is not None and control.can_write(subject, m.get_level()):
            m.clear()
            print("Message removed.")
            return True
        print("Access denied or message unavailable.")
        return False

    def add(self, text, author, date, level, subject):
        if control.can_write(subject, level):
            self._messages.append(message.Message(text, author, date, level))
            print("Message added.")
            return True
        print("Access denied.")
        return False

    def _read_messages(self, filename):
        # Trusted initialization, not a user operation.
        with open(filename, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                classification, author, date, text = line.rstrip("\r\n").split("|", 3)
                level = control.get_security_level(classification)
                self._messages.append(message.Message(text, author, date, level))