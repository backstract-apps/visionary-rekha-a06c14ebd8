from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Departments(BaseModel):
    name: str
    location: Optional[str]=None


class ReadDepartments(BaseModel):
    name: str
    location: Optional[str]=None
    class Config:
        from_attributes = True


class Employees(BaseModel):
    name: str
    email: Optional[str]=None
    hire_date: Optional[datetime.date]=None
    dept_id: Optional[Union[int, float]]=None


class ReadEmployees(BaseModel):
    name: str
    email: Optional[str]=None
    hire_date: Optional[datetime.date]=None
    dept_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    email: Optional[str]=None
    password: Optional[str]=None


class ReadUsers(BaseModel):
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    email: Optional[str]=None
    password: Optional[str]=None
    class Config:
        from_attributes = True




class PutEmployeesEmpId(BaseModel):
    emp_id: int = Field(...)
    name: str = Field(..., max_length=100)
    email: Optional[str]=None
    hire_date: Optional[Any]=None
    dept_id: Optional[int]=None

    class Config:
        from_attributes = True



class PostDepartments(BaseModel):
    name: str = Field(..., max_length=100)
    location: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmployees(BaseModel):
    name: str = Field(..., max_length=100)
    email: Optional[str]=None
    hire_date: Optional[Any]=None
    dept_id: Optional[int]=None

    class Config:
        from_attributes = True



class PutDepartmentsDeptId(BaseModel):
    dept_id: int = Field(...)
    name: str = Field(..., max_length=100)
    location: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    email: str = Field(..., max_length=100)

    @field_validator('email')
    def validate_email(cls, value: Optional[str]):
        if value is None:
            if False:
                return value
            else:
                raise ValueError("Field 'email' cannot be None")
        # Ensure re is imported in the generated file
        pattern = r'''^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'''
        if isinstance(value, str) and not re.match(pattern, value):
            # Use repr() for the regex pattern in the error for clarity
            raise ValueError(f"Field 'email' does not match regex pattern")
        return value
    password: str = Field(..., max_length=8)

    @field_validator('password')
    def validate_password(cls, value: Optional[str]):
        if value is None:
            if False:
                return value
            else:
                raise ValueError("Field 'password' cannot be None")
        # Ensure re is imported in the generated file
        pattern = r'''^[a-zA-Z0-9!@#$%^&*()-_+=.,/?]{8,64}$'''
        if isinstance(value, str) and not re.match(pattern, value):
            # Use repr() for the regex pattern in the error for clarity
            raise ValueError(f"Field 'password' does not match regex pattern")
        return value

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: int = Field(...)
    first_name: Optional[str]=None
    last_name: Optional[str]=None
    email: Optional[str]=None
    password: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetEmployeesEmpIdQueryParams(BaseModel):
    """Query parameter validation for get_employees_emp_id"""
    emp_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmployeesEmpIdQueryParams(BaseModel):
    """Query parameter validation for delete_employees_emp_id"""
    emp_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetDepartmentsDeptIdQueryParams(BaseModel):
    """Query parameter validation for get_departments_dept_id"""
    dept_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class DeleteDepartmentsDeptIdQueryParams(BaseModel):
    """Query parameter validation for delete_departments_dept_id"""
    dept_id: Optional[Union[int, float]] = Field(None)

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
