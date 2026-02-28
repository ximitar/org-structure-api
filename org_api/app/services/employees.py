from sqlalchemy.ext.asyncio import AsyncSession
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate
from app.services.departments import get_department_or_404

async def create_employee(session: AsyncSession, dept_id: int, data: EmployeeCreate) -> Employee:
    await get_department_or_404(session, dept_id)
    emp = Employee(
        department_id=dept_id,
        full_name=data.full_name,
        position=data.position,
        hired_at=data.hired_at,
    )
    session.add(emp)
    await session.commit()
    await session.refresh(emp)
    return emp