# Importing the enum module
from enum import Enum

# Declaring the enum for faculty's status — Active, Left, Retired, 
class StatusEnum(Enum):
    ACTIVE = "Active"
    IN_ACTIVE = "Inactive"
    ON_LEAVE = "On leave"
    RESIGNED = "Resigned"
    TERMINATED = "Terminated"
