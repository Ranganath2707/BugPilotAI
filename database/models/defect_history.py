from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base


class DefectHistory(Base):

    __tablename__ = "defect_history"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    defect_id: Mapped[int] = mapped_column(
        ForeignKey("defects.id"),
        nullable=False,
        index=True
    )

    old_status: Mapped[str | None] = mapped_column(
        String(30)
    )

    new_status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    changed_by: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    comments: Mapped[str | None] = mapped_column(Text)

    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )