from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.schemas.department import DepartmentCreate, DepartmentUpdate, DepartmentOut, DepartmentTree
from app.schemas.employee import EmployeeCreate, EmployeeOut
from app.services.departments import create_department, patch_department, delete_department
from app.services.employees import create_employee
from app.services.departments_read import get_department_tree

router = APIRouter(prefix="/departments", tags=["departments"])

@router.post("/", response_model=DepartmentOut, status_code=201)
async def api_create_department(payload: DepartmentCreate, session: AsyncSession = Depends(get_session)):
    return await create_department(session, payload)

@router.post("/{dept_id}/employees/", response_model=EmployeeOut, status_code=201)
async def api_create_employee(dept_id: int, payload: EmployeeCreate, session: AsyncSession = Depends(get_session)):
    return await create_employee(session, dept_id, payload)

@router.get("/{dept_id}", response_model=DepartmentTree)
async def api_get_department(
    dept_id: int,
    depth: int = Query(1, ge=1, le=5),
    include_employees: bool = Query(True),
    session: AsyncSession = Depends(get_session),
):
    return await get_department_tree(session, dept_id, depth, include_employees)

@router.patch("/{dept_id}", response_model=DepartmentOut)
async def api_patch_department(dept_id: int, payload: DepartmentUpdate, session: AsyncSession = Depends(get_session)):
    return await patch_department(session, dept_id, payload)

@router.delete("/{dept_id}", status_code=204)
async def api_delete_department(
    dept_id: int,
    mode: str = Query(..., pattern="^(cascade|reassign)$"),
    reassign_to_department_id: int | None = Query(None),
    session: AsyncSession = Depends(get_session),
):
    await delete_department(session, dept_id, mode, reassign_to_department_id)
    return None