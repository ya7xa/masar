from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Governorate(Base):
    __tablename__ = "governorate"
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name_ar: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class Wilayat(Base):
    __tablename__ = "wilayat"
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    governorate_code: Mapped[str] = mapped_column(
        ForeignKey("governorate.code", ondelete="RESTRICT"), index=True, nullable=False
    )
    name_ar: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)


class Sector(Base):
    __tablename__ = "sector"
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    name_ar: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
