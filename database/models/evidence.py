from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Boolean,
    Integer,
    ForeignKey,
    DateTime,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database.models.base import Base

class Evidence(Base):

    __tablename__ = "evidence"

    __table_args__ = (
        CheckConstraint(
            "defect_id IS NOT NULL OR "
            "execution_result_id IS NOT NULL",
            name="ck_evidence_parent"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    evidence_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    defect_id: Mapped[int | None] = mapped_column(
        ForeignKey("defects.id"),
        index=True
    )

    execution_result_id: Mapped[int | None] = mapped_column(
        ForeignKey("execution_results.id"),
        index=True
    )

    file_path: Mapped[str | None] = mapped_column(
        Text
    )

    file_format: Mapped[str | None] = mapped_column(
        String(20)
    )

    file_size_bytes: Mapped[int | None] = mapped_column(
        Integer
    )

    width: Mapped[int | None] = mapped_column(
        Integer
    )

    height: Mapped[int | None] = mapped_column(
        Integer
    )

    sha256: Mapped[str | None] = mapped_column(
        String(64)
    )

    evidence_status: Mapped[str] = mapped_column(
        String(30),
        server_default="PENDING"
    )

    integrity_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )