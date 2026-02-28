from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from app.models.department import Department
from app.models.employee import Employee
from app.schemas.department import DepartmentCreate, DepartmentUpdate
from app.services.tree import is_descendant

async def get_department_or_404(session: AsyncSession, dept_id: int) -> Department:
    dept = await session.get(Department, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    return dept

async def create_department(session: AsyncSession, data: DepartmentCreate) -> Department:
    if data.parent_id is not None:
        await get_department_or_404(session, data.parent_id)

    dept = Department(name=data.name, parent_id=data.parent_id)
    session.add(dept)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Department name must be unique within the same parent")
    await session.refresh(dept)
    return dept

async def patch_department(session: AsyncSession, dept_id: int, data: DepartmentUpdate) -> Department:
    dept = await get_department_or_404(session, dept_id)

    if "parent_id" in data.model_fields_set:
        if data.parent_id == dept_id:
            raise HTTPException(status_code=400, detail="Department cannot be parent of itself")

        if data.parent_id is not None:
            await get_department_or_404(session, data.parent_id)
            if await is_descendant(session, dept_id, data.parent_id):
                raise HTTPException(status_code=409, detail="Cannot move department into its subtree")
        dept.parent_id = data.parent_id

    if data.name is not None:
        dept.name = data.name

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Department name must be unique within the same parent")

    await session.refresh(dept)
    return dept

async def delete_department(session: AsyncSession, dept_id: int, mode: str, reassign_to_department_id: int | None):
    dept = await get_department_or_404(session, dept_id)

    if mode == "cascade":
        await session.delete(dept)
        await session.commit()
        return

    if mode == "reassign":
        if reassign_to_department_id is None:
            raise HTTPException(status_code=400, detail="reassign_to_department_id is required for mode=reassign")
        if reassign_to_department_id == dept_id:
            raise HTTPException(status_code=400, detail="Cannot reassign to the same department")
        target = await get_department_or_404(session, reassign_to_department_id)

        await session.execute(
            update(Employee).where(Employee.department_id == dept_id).values(department_id=target.id)
        )
        # детей "поднимаем" на уровень родителя удаляемого департамента
        await session.execute(
            update(Department).where(Department.parent_id == dept_id).values(parent_id=dept.parent_id)
        )

        await session.delete(dept)
        await session.commit()
        return

    raise HTTPException(status_code=400, detail="mode must be cascade or reassign")