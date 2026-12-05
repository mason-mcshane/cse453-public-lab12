########################################################################
# COMPONENT:
#    CONTROL
# Author:
#    Br. Helfrich, Kyle Mueller, <your name here if you made a change>
# Summary: 
#    This class stores the notion of Bell-LaPadula
########################################################################

from enum import IntEnum

class SecurityLevel(IntEnum):
    PUBLIC = 0
    CONFIDENTIAL = 1
    PRIVILEGED = 2
    SECRET = 3

USER_LEVELS = {
    "AdmiralAbe": SecurityLevel.SECRET,
    "CaptainCharlie": SecurityLevel.PRIVILEGED,
    "SeamanSam": SecurityLevel.CONFIDENTIAL,
    "SeamanSue": SecurityLevel.CONFIDENTIAL,
    "SeamanSly": SecurityLevel.CONFIDENTIAL
}

def get_user_level(username):
    return USER_LEVELS.get(username, SecurityLevel.PUBLIC)

def get_security_level(level):
    return SecurityLevel[level.strip().upper()]

# Simple security property: No read up
def can_read(subject, asset):
    return subject >= asset

# Star property: No write down
def can_write(subject, asset):
    return subject <= asset