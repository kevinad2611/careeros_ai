import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class TaxonomyNode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Master Data 3-level Career Industry Taxonomy node (L1 Group -> L2 Sector -> L3 Spec)."""

    __tablename__ = "taxonomy_nodes"
    __table_args__ = (
        CheckConstraint("level IN (1, 2, 3)", name="ck_taxonomy_nodes_level"),
        CheckConstraint(
            "(level = 1 AND parent_code IS NULL) OR (level IN (2, 3) AND parent_code IS NOT NULL)",
            name="ck_taxonomy_nodes_parent_level",
        ),
        Index("idx_taxonomy_nodes_level_parent", "level", "parent_code", "sort_order"),
        Index("idx_taxonomy_nodes_active", "is_active", "deleted_at"),
    )

    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    parent_code: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("taxonomy_nodes.code", ondelete="RESTRICT"),
        nullable=True,
    )
    name_vi: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    description_vi: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    legacy_user_class: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="engineer",
        server_default=text("'engineer'"),
    )
    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    effective_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class TaxonomyAlias(UUIDPrimaryKeyMixin, Base):
    """Search aliases and legacy code mappings resolving to canonical taxonomy_nodes.code."""

    __tablename__ = "taxonomy_aliases"
    __table_args__ = (
        Index("idx_taxonomy_aliases_canonical", "canonical_code"),
    )

    old_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    canonical_code: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("taxonomy_nodes.code", ondelete="CASCADE"),
        nullable=False,
    )
    alias_vi: Mapped[str | None] = mapped_column(String(200), nullable=True)
    alias_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    effective_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
