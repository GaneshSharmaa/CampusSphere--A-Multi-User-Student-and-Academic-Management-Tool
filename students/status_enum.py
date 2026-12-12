# Importing the enum module
from enum import Enum

# Declaring the enum for student's status
class StatusEnum(Enum):
    ACTIVE = "Active"
    GRADUATED = "Graduated"
    SUSPENDED = "Suspended"
    WITHDRAWN = "Withdrawn"
