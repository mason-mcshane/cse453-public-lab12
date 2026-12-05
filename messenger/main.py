########################################################################
# Program:
#    Lab 12, Bell-LaPadula
# Author:
#    Br. Helfrich, Kyle Mueller, <your name here if you made a change>
# Summary: 
#    This program is designed to keep track of a number of secret
#    messages. IT will display messages to the appropriate users
#    and withhold messages from those lacking the authority.
########################################################################

from os import path
import interact
import messages

FILE_NAME = path.join(path.dirname(path.abspath(__file__)), "messages.txt")


def display_options():
    print("\td .. Display the list of messages\n"
          "\ts .. Show one message\n"
          "\ta .. Add a new message\n"
          "\tu .. Update an existing message\n"
          "\tr .. Delete an existing message\n"
          "\to .. Display this list of options\n"
          "\tl .. Log out\n")


def session(messages_):
    print("Users:")
    interact.display_users()
    username = input("\nWhat is your username? ")
    password = input("What is your password? ")
    try:
        user = interact.Interact(username, password, messages_)
    except PermissionError:
        print("Login rejected.")
        return
    print(f"\nWelcome, {username}. Please select an option:\n")
    display_options()
    options = {"o": display_options, "d": user.display, "s": user.show,
               "a": user.add, "u": user.update, "r": user.remove}
    while True:
        option = input(f"{username}> ").strip().lower()
        if option == "l":
            print(f"Goodbye, {username}")
            return
        if option not in options:
            print("Unknown option.")
            continue
        try:
            options[option]()
        except ValueError:
            print("Invalid message ID.")


def main():
    messages_ = messages.Messages(FILE_NAME)
    while True:
        session(messages_)
        if input("Will another user be logging in? (y/n) ").upper() != "Y":
            break
    return 0


if __name__ == "__main__":
    main()