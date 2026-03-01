from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from datetime import datetime


class ResumeCreate(BaseModel):
    title: str = "Untitled Resume"
    template_id: str = "professional-clean"
    target_job_title: Optional[str] = None
    target_company: Optional[str] = None
    # All content fields — used when importing from PDF
    personal_info: Optional[Dict[str, Any]] = None
    summary: Optional[str] = None
    experience: Optional[List[Dict[str, Any]]] = None
    education: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[Any]] = None
    projects: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[List[Dict[str, Any]]] = None
    languages: Optional[List[Dict[str, Any]]] = None


class ResumeUpdate(BaseModel):
    title: Optional[str] = None
    template_id: Optional[str] = None
    personal_info: Optional[Dict[str, Any]] = None
    summary: Optional[str] = None
    experience: Optional[List[Dict[str, Any]]] = None
    education: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[Any]] = None
    projects: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[List[Dict[str, Any]]] = None
    languages: Optional[List[Dict[str, Any]]] = None
    awards: Optional[List[Any]] = None
    volunteer: Optional[List[Any]] = None
    custom_sections: Optional[List[Any]] = None
    style_config: Optional[Dict[str, Any]] = None
    target_job_title: Optional[str] = None
    target_company: Optional[str] = None
    status: Optional[str] = None


class ResumeResponse(BaseModel):
    id: str
    title: str
    slug: Optional[str] = None
    status: str = "draft"
    template_id: str = "professional-clean"
    target_job_title: Optional[str] = None
    personal_info: Optional[Dict[str, Any]] = None
    summary: Optional[str] = None
    experience: Optional[List[Dict[str, Any]]] = None
    education: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[Any]] = None
    projects: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[List[Dict[str, Any]]] = None
    languages: Optional[List[Dict[str, Any]]] = None
    awards: Optional[List[Any]] = None
    style_config: Optional[Dict[str, Any]] = None
    ats_score: Optional[int] = None
    version: int = 1
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ResumeListItem(BaseModel):
    id: str
    title: str
    status: str = "draft"
    template_id: str = "professional-clean"
    target_job_title: Optional[str] = None
    ats_score: Optional[int] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AIEnhanceRequest(BaseModel):
    content: str
    section_type: str = "experience"
    tone: str = "professional"
    job_title: Optional[str] = None
    provider: Optional[str] = None


class CoverLetterCreate(BaseModel):
    title: str = "Untitled Cover Letter"
    resume_id: Optional[str] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    content: Optional[str] = None


class CoverLetterResponse(BaseModel):
    id: str
    title: str
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    content: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
