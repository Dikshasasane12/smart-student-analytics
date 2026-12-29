"""Rename and delete classes, subjects and examinations."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from database.models import Examination, SchoolClass, Subject

MODELS = {"Class": SchoolClass, "Subject": Subject, "Examination": Examination}


def options(kind: str) -> dict[int, str]:
    with SessionLocal() as session:
        rows = session.scalars(select(MODELS[kind]).order_by(MODELS[kind].name))
        if kind == "Class":
            return {r.id: f"{r.name} - {r.section}" for r in rows}
        if kind == "Examination":
            return {r.id: f"{r.name} ({r.exam_date:%d-%m-%Y}) #{r.id}" for r in rows}
        return {r.id: r.name for r in rows}


def get_name(kind: str, row_id: int) -> str:
    with SessionLocal() as session:
        return session.get(MODELS[kind], row_id).name


def rename(kind: str, row_id: int, name: str) -> str | None:
    name = name.strip()
    if not name:
        return "Name is required."
    if kind == "Class":
        name = name.upper()
    elif kind == "Subject" and any(
            key != row_id and other.lower() == name.lower()
            for key, other in options(kind).items()):
        return "This subject already exists."
    with SessionLocal() as session:
        session.get(MODELS[kind], row_id).name = name
        try:
            session.commit()
        except IntegrityError:
            return f"This {kind.lower()} already exists."
    return None


def delete(kind: str, row_id: int) -> str | None:
    with SessionLocal() as session:
        session.delete(session.get(MODELS[kind], row_id))
        try:
            session.commit()
        except IntegrityError:
            return f"This {kind.lower()} is in use, so it cannot be deleted."
    return None