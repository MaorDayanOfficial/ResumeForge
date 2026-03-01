from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.core.database import get_db
from app.models import CoverLetter, Resume
from app.schemas.schemas import CoverLetterCreate, CoverLetterResponse
from app.services.ai_service import AIService
from app.core.config import settings

router = APIRouter(prefix="/cover-letters", tags=["Cover Letters"])


class GenerateCoverLetterRequest(BaseModel):
    resume_id: str
    company_name: str
    job_title: str
    job_description: Optional[str] = None


@router.get("", response_model=list[CoverLetterResponse])
async def list_cover_letters(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CoverLetter).order_by(desc(CoverLetter.updated_at)))
    return result.scalars().all()


@router.post("", response_model=CoverLetterResponse, status_code=201)
async def create_cover_letter(data: CoverLetterCreate, db: AsyncSession = Depends(get_db)):
    cl = CoverLetter(**data.model_dump())
    db.add(cl)
    await db.flush()
    await db.refresh(cl)
    return cl


@router.post("/generate")
async def generate_cover_letter(
    data: GenerateCoverLetterRequest, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Resume).where(Resume.id == data.resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    resume_data = {
        "personal_info": resume.personal_info or {},
        "summary": resume.summary or "",
        "experience": resume.experience or [],
        "skills": resume.skills or [],
    }

    provider = "claude" if settings.CLAUDE_API_KEY else "gemini"
    content = await AIService.generate_cover_letter(
        resume_data, data.company_name, data.job_title, data.job_description, provider
    )

    cl = CoverLetter(
        title=f"Cover Letter - {data.company_name}",
        resume_id=data.resume_id, company_name=data.company_name,
        job_title=data.job_title, content=content,
    )
    db.add(cl)
    await db.flush()
    await db.refresh(cl)
    return CoverLetterResponse.model_validate(cl)


@router.delete("/{cl_id}", status_code=204)
async def delete_cover_letter(cl_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CoverLetter).where(CoverLetter.id == cl_id))
    cl = result.scalar_one_or_none()
    if not cl:
        raise HTTPException(status_code=404)
    await db.delete(cl)
