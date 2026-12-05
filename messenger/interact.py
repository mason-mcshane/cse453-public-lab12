########################################################################
# COMPONENT:
#    INTERACT
# Author:
#    Br. Helfrich, Kyle Mueller, <your name here if you made a change>
# Summary: 
#    This class allows one user to interact with the system
########################################################################

import control


class Interact:
    def __init__(self, username, password, messages):
        if not self._authenticate(username, password):
            raise PermissionError("Invalid password.")
        self._username = username
        self._level = control.get_user_level(username)
        self._p_messages = messages

    def show(self):
        self._p_messages.show(self._prompt_for_id("display"), self._level)

    def display(self):
        print("Messages:")
        self._p_messages.display(self._level)

    def add(self):
        text = self._prompt_for_line("message")
        date = self._prompt_for_line("date")
        try:
            choices = "/".join(level.name.title() for level in control.SecurityLevel)
            level = control.get_security_level(input(f"Security level ({choices}): "))
        except KeyError:
            print("Invalid security level.")
            return
        self._p_messages.add(text, self._username, date, level, self._level)

    def update(self):
        id_ = self._prompt_for_id("update")
        text = self._prompt_for_line("message")
        self._p_messages.update(id_, text, self._level)

    def remove(self):
        self._p_messages.remove(self._prompt_for_id("delete"), self._level)

    def _prompt_for_line(self, verb):
        return input(f"Please provide a {verb}: ")

    def _prompt_for_id(self, verb):
        return int(input(f"Select the message ID to {verb}: "))

    def _authenticate(self, username, password):
        return bool(username.strip()) and password == "password"


def display_users():
    for username in control.USER_LEVELS:
        print(f"\t{username}")
    print("\tOther usernames (Public)")
