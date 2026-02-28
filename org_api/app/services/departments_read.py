from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from app.models.department import Department
from app.models.employee import Employee
from app.schemas.department import DepartmentTree, DepartmentOut
from app.schemas.employee import EmployeeOut

async def build_tree(session: AsyncSession, dept: Department, depth: int, include_employees: bool) -> DepartmentTree:
    employees: list[EmployeeOut] = []
    if include_employees:
        q = select(Employee).where(Employee.department_id == dept.id).order_by(Employee.created_at.asc())
        rows = (await session.execute(q)).scalars().all()
        employees = [EmployeeOut.model_validate(x) for x in rows]

    children: list[DepartmentTree] = []
    if depth > 0:
        q = select(Department).where(Department.parent_id == dept.id).order_by(Department.created_at.asc())
        childs = (await session.execute(q)).scalars().all()
        for ch in childs:
            children.append(await build_tree(session, ch, depth - 1, include_employees))

    return DepartmentTree(
        department=DepartmentOut.model_validate(dept),
        employees=employees,
        children=children,
    )

async def get_department_tree(session: AsyncSession, dept_id: int, depth: int, include_employees: bool) -> DepartmentTree:
    dept = await session.get(Department, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    depth = max(1, min(depth, 5))
    return await build_tree(session, dept, depth, include_employees)