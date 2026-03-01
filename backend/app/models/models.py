import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Text, Boolean, Integer, Float, DateTime,
    ForeignKey, JSON, Index
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def new_id():
    return str(uuid.uuid4())


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(String(36), primary_key=True, default=new_id)
    title = Column(String(255), nullable=False, default="Untitled Resume")
    slug = Column(String(255), index=True)
    status = Column(String(20), default="draft")
    template_id = Column(String(50), default="professional-clean")
    target_job_title = Column(String(255))
    target_company = Column(String(255))

    # Resume content (all JSON)
    personal_info = Column(JSON, default=dict)
    summary = Column(Text, default="")
    experience = Column(JSON, default=list)
    education = Column(JSON, default=list)
    skills = Column(JSON, default=list)
    projects = Column(JSON, default=list)
    certifications = Column(JSON, default=list)
    languages = Column(JSON, default=list)
    awards = Column(JSON, default=list)
    volunteer = Column(JSON, default=list)
    custom_sections = Column(JSON, default=list)

    # Style
    style_config = Column(JSON, default=lambda: {
        "font_family": "Helvetica",
        "font_size": 11,
        "line_height": 1.4,
        "margin_top": 0.5,
        "margin_bottom": 0.5,
        "margin_left": 0.6,
        "margin_right": 0.6,
        "color_primary": "#1a1a2e",
        "color_accent": "#16213e",
        "color_text": "#333333",
        "section_spacing": 14,
    })

    # ATS
    ats_score = Column(Integer)
    ats_details = Column(JSON)

    # Meta
    version = Column(Integer, default=1)
    is_public = Column(Boolean, default=False)
    share_token = Column(String(64))
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    exports = relationship("ResumeExport", back_populates="resume", cascade="all, delete-orphan")
    cover_letters = relationship("CoverLetter", back_populates="resume", cascade="all, delete-orphan")


class ResumeExport(Base):
    __tablename__ = "resume_exports"

    id = Column(String(36), primary_key=True, default=new_id)
    resume_id = Column(String(36), ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    format = Column(String(10), nullable=False)
    file_path = Column(String(500))
    file_size = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    resume = relationship("Resume", back_populates="exports")


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(String(36), primary_key=True, default=new_id)
    resume_id = Column(String(36), ForeignKey("resumes.id", ondelete="SET NULL"))
    title = Column(String(255), default="Untitled Cover Letter")
    company_name = Column(String(255))
    job_title = Column(String(255))
    content = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    resume = relationship("Resume", back_populates="cover_letters")


class Template(Base):
    __tablename__ = "templates"

    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    category = Column(String(50), default="professional")
    thumbnail_url = Column(String(500))
    is_premium = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    style_defaults = Column(JSON, default=dict)
    layout_config = Column(JSON, default=dict)
    html_template = Column(Text, default="")
    css_template = Column(Text, default="")
    usage_count = Column(Integer, default=0)
    rating = Column(Float, default=4.5)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
