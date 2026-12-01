# Import all SQLAlchemy models
from departments.models import Department
from faculties.models import Faculty
from roles.models import Role
from students.models import Student
from users.models import User
from institutes.institute_model import Institute
from institutes.users_institutes_model import Membership
from programs.models import Program, ProgramSubject
from subjects.models import Subject
from attendance.models import Attendance
from fees.models import Fee
from marks.models import Mark
from salary.models import Salary
from schedules.models import Schedule

