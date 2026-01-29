from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    from fastapi import HTTPException

    # ISO format with timezone handling
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            pass
    # supported datetime formats
    formats_to_try = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%d-%m-%YT%H:%M:%S",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
    ]
    for fmt in formats_to_try:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue

    raise HTTPException(
        status_code=422,
        detail=f"Improper format in datetime: {date_string}. Expected formats: ISO 8601, YYYY-MM-DD [HH:MM:SS[.ffffff]], or DD-MM-YYYY [HH:MM:SS]",
    )


async def get_employees_emp_id(
    request: Request, db: Session, emp_id: Union[int, float]
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.emp_id == emp_id))

    employees_one = query.first()

    employees_one = (
        (
            employees_one.to_dict()
            if hasattr(employees_one, "to_dict")
            else vars(employees_one)
        )
        if employees_one
        else employees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_one": employees_one},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    import jwt

    try:
        decode_token = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"token": decode_token, "users_deleted": users_deleted},
    }
    return res


async def get_employees(request: Request, db: Session):

    query = db.query(models.Employees)

    employees_all = query.all()
    employees_all = (
        [new_data.to_dict() for new_data in employees_all]
        if employees_all
        else employees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_all": employees_all},
    }
    return res


async def put_employees_emp_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmployeesEmpId,
):
    emp_id: Union[int, float] = raw_data.emp_id
    name: str = raw_data.name
    email: str = raw_data.email
    hire_date: datetime.date = convert_to_datetime(raw_data.hire_date)
    dept_id: Union[int, float] = raw_data.dept_id

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.emp_id == emp_id))
    employees_edited_record = query.first()

    if employees_edited_record:
        for key, value in {
            "name": name,
            "email": email,
            "emp_id": emp_id,
            "dept_id": dept_id,
            "hire_date": hire_date,
        }.items():
            setattr(employees_edited_record, key, value)

        db.commit()

        db.refresh(employees_edited_record)

        employees_edited_record = (
            employees_edited_record.to_dict()
            if hasattr(employees_edited_record, "to_dict")
            else vars(employees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_edited_record": employees_edited_record},
    }
    return res


async def delete_employees_emp_id(
    request: Request, db: Session, emp_id: Union[int, float]
):

    query = db.query(models.Employees)
    query = query.filter(and_(models.Employees.emp_id == emp_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        employees_deleted = record_to_delete.to_dict()
    else:
        employees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_deleted": employees_deleted},
    }
    return res


async def get_departments(request: Request, db: Session):

    query = db.query(models.Departments)

    departments_all = query.all()
    departments_all = (
        [new_data.to_dict() for new_data in departments_all]
        if departments_all
        else departments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_all": departments_all},
    }
    return res


async def post_departments(
    request: Request,
    db: Session,
    raw_data: schemas.PostDepartments,
):
    name: str = raw_data.name
    location: str = raw_data.location

    record_to_be_added = {"name": name, "location": location}
    new_departments = models.Departments(**record_to_be_added)
    db.add(new_departments)
    db.commit()
    db.refresh(new_departments)
    departments_inserted_record = new_departments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_inserted_record": departments_inserted_record},
    }
    return res


async def get_departments_dept_id(
    request: Request, db: Session, dept_id: Union[int, float]
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.dept_id == dept_id))

    departments_one = query.first()

    departments_one = (
        (
            departments_one.to_dict()
            if hasattr(departments_one, "to_dict")
            else vars(departments_one)
        )
        if departments_one
        else departments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_one": departments_one},
    }
    return res


async def delete_departments_dept_id(
    request: Request, db: Session, dept_id: Union[int, float]
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.dept_id == dept_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        departments_deleted = record_to_delete.to_dict()
    else:
        departments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_deleted": departments_deleted},
    }
    return res


async def get_users(request: Request, db: Session):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    import jwt

    try:
        decode_token = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"token": decode_token, "users_all": users_all},
    }
    return res


async def post_employees(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmployees,
):
    name: str = raw_data.name
    email: str = raw_data.email
    hire_date: datetime.date = convert_to_datetime(raw_data.hire_date)
    dept_id: Union[int, float] = raw_data.dept_id

    record_to_be_added = {
        "name": name,
        "email": email,
        "dept_id": dept_id,
        "hire_date": hire_date,
    }
    new_employees = models.Employees(**record_to_be_added)
    db.add(new_employees)
    db.commit()
    db.refresh(new_employees)
    employees_inserted_record = new_employees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"employees_inserted_record": employees_inserted_record},
    }
    return res


async def put_departments_dept_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDepartmentsDeptId,
):
    dept_id: Union[int, float] = raw_data.dept_id
    name: str = raw_data.name
    location: str = raw_data.location

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.dept_id == dept_id))
    departments_edited_record = query.first()

    if departments_edited_record:
        for key, value in {
            "name": name,
            "dept_id": dept_id,
            "location": location,
        }.items():
            setattr(departments_edited_record, key, value)

        db.commit()

        db.refresh(departments_edited_record)

        departments_edited_record = (
            departments_edited_record.to_dict()
            if hasattr(departments_edited_record, "to_dict")
            else vars(departments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_edited_record": departments_edited_record},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    first_name: str = raw_data.first_name

    header_authorization: str = request.headers.get("header-authorization")
    last_name: str = raw_data.last_name

    header_authorization: str = request.headers.get("header-authorization")
    email: str = raw_data.email

    header_authorization: str = request.headers.get("header-authorization")
    password: str = raw_data.password

    header_authorization: str = request.headers.get("header-authorization")

    key = """Vb6_te91Chcfru_8lBfBCMibvXWFkTadTR5ALZdQotI="""
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    import json
    import os
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    import base64

    if key.strip().startswith("-----BEGIN"):
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend(),
        )
        key = base64.urlsafe_b64encode(kdf.derive(key.encode()))
    from cryptography.fernet import Fernet

    f = Fernet(key if isinstance(key, bytes) else key.encode())
    plaintext = password
    if not isinstance(plaintext, str):
        plaintext = json.dumps(plaintext)
    encrpt_passwords = f.encrypt(plaintext.encode()).decode("utf-8")

    record_to_be_added = {
        "email": email,
        "password": encrpt_passwords,
        "last_name": last_name,
        "first_name": first_name,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    import jwt

    secret_key = """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"""
    bs_jwt_payload = {
        "exp": int((datetime.utcnow() + timedelta(seconds=100000)).timestamp()),
        "data": users_inserted_record,
    }

    token = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"token": token, "users_inserted_record": users_inserted_record},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    import jwt

    try:
        decode_token = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"token": decode_token, "users_one": users_one},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id

    header_authorization: str = request.headers.get("header-authorization")
    first_name: str = raw_data.first_name

    header_authorization: str = request.headers.get("header-authorization")
    last_name: str = raw_data.last_name

    header_authorization: str = request.headers.get("header-authorization")
    email: str = raw_data.email

    header_authorization: str = request.headers.get("header-authorization")
    password: str = raw_data.password

    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "last_name": last_name,
            "first_name": first_name,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    import jwt

    try:
        decode_token = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"token": decode_token, "users_edited_record": users_edited_record},
    }
    return res
