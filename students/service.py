# Import the required modules
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Importing the database models
from students.models import Student
from institutes.users_institutes_model import Membership
from departments.models import Department

# Importing the schemas
from students.schemas import StudentCreate, StudentQueryParams, StudentResponse, StudentUpdate


# ----- For fetching the students using query parameters -----
async def search_student(
    db: AsyncSession,
    param: StudentQueryParams,
    institute_id: int
) -> list[Student]:
    # Query
    query = select(Student).where(Student.institute_id == institute_id)

    # Query parameters
    if param.first_name is not None:
        query = query.where(
            Student.first_name.ilike(f"%{param.first_name}%")
        )
    if param.last_name is not None:
        query = query.where(
            Student.last_name.ilike(f"%{param.last_name}%")
        )
    if param.dob is not None:
        query = query.where(
            Student.dob == param.dob
        )
    if param.sex is not None:
        query = query.where(
            Student.sex == param.sex
        )
    if param.address is not None:
        query = query.where(
            Student.address.ilike(f"%{param.address}%")
        )
    if param.date_of_admission is not None:
        query = query.where(
            Student.date_of_admission == param.date_of_admission
        )
    if param.dept_code is not None:
        query = query.join(Student.department).where(
            Department.dept_code.ilike(f"%{param.dept_code}%")
        )


    result = await db.scalars(query)
    students = result.all()
    return students

# ----- For creating a student (admin accessed only) -----
async def create_new_student(
    db: AsyncSession,
    student_data: StudentCreate,
    institute_id: int
) -> Student:
    user_exists = await db.scalar(
        select(User)
        .join(Membership, Membership.user_id == User.id)
        .where(
            User.id == student_data.user_id,
            Membership.institute_id == institute_id,
        )
    )

    if user_exists is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "User not found."
        )

    student_exists = await db.scalar(select(Student).where(
        Student.user_id == student_data.user_id,
        Student.institute_id == institute_id,
    ))

    if student_exists is not None:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "Student already exists."
        )

    department = await db.scalar(select(Department).where(
        Department.dept_code == student_data.dept_code,
        Department.institute_id == institute_id,
    ))
    
    if department is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Department not found in the current institute.",
        )

    student = Student(
        **student_data.model_dump(exclude={"dept_code", "program_id"}),
        dept_id = department.id,
        institute_id = institute_id,
    )

    db.add(student)

    await db.commit()
    await db.refresh(student)

    return student

# --------- For updating the existing student ---------
async def update_student(
    db: AsyncSession,
    student_id: int,
    student_data: StudentUpdate,
    institute_id: int
) -> Student:
    # Check if student with student_id exists
    student = await db.scalar(
        select(Student).where(
            Student.id == student_id,
            Student.institute_id == institute_id,
        )
    )
    
    # If no, raise HTTP exception
    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student doesn't exists."
        )

    update_data = student_data.model_dump(exclude_unset=True)
    
    if "dept_code" in update_data:
        department = await db.scalar(select(Department).where(
            Department.dept_code == update_data.pop("dept_code"),
            Department.institute_id == institute_id,
        ))
        
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found in the current institute.",
        )
    
    update_data["dept_id"] = department.id

    for key, value in update_data.items():
        setattr(student, key, value)

    db.add(student)
    await db.commit()
    await db.refresh(student)

    return student

# ------------- For deleting the student -------------
async def delete_student(
    db: AsyncSession,
    student_id: int,
    institute_id: int
) -> None:
    # Check if student with student_id exists
    student = await db.scalar(
        select(Student).where(
            Student.id == student_id,
            Student.institute_id == institute_id,
        )
    )

    # If no, raise HTTP exception
    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found."
        )

    await db.delete(student)
    await db.commit()

