from sqlalchemy import Integer, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=True,
    )
    created_at: Mapped["DateTime"] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    parent = relationship(
        "Department",
        remote_side=[id],
        back_populates="children",
        passive_deletes=True,
    )
    children = relationship(
        "Department",
        back_populates="parent",
        passive_deletes=True,
    )

    employees = relationship(
        "Employee",
        back_populates="department",
        passive_deletes=True,
    )

# Уникальность имени среди "соседей" (в рамках одного parent).
# В Postgres NULL в UNIQUE считается "разным", поэтому для корня используем coalesce.
Index(
    "uq_departments_parent_name",
    func.coalesce(Department.parent_id, -1),
    Department.name,
    unique=True,
)