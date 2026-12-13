# Importing the enum module
from enum import Enum

# Declaring the enum for user's sex
class SexEnum(str, Enum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"
