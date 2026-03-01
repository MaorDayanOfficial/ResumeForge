from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from slugify import slugify

from app.core.database import get_db
from app.models import Resume
from app.schemas.schemas import ResumeCreate, ResumeUpdate, ResumeResponse, ResumeListItem

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.get("", response_model=list[ResumeListItem])
async def list_resumes(
    status: str = None,
    per_page: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Resume).order_by(desc(Resume.updated_at)).limit(per_page)
    if status:
        query = query.where(Resume.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("", response_model=ResumeResponse, status_code=201)
async def create_resume(data: ResumeCreate, db: AsyncSession = Depends(get_db)):
    resume = Resume(
        title=data.title,
        slug=slugify(data.title),
        template_id=data.template_id,
        target_job_title=data.target_job_title,
        target_company=data.target_company,
        # Populate all content fields (used by import flow)
        personal_info=data.personal_info or {},
        summary=data.summary or "",
        experience=data.experience or [],
        education=data.education or [],
        skills=data.skills or [],
        projects=data.projects or [],
        certifications=data.certifications or [],
        languages=data.languages or [],
    )
    db.add(resume)
    await db.flush()
    await db.refresh(resume)
    return resume


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(resume_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


@router.put("/{resume_id}", response_model=ResumeResponse)
async def update_resume(resume_id: str, data: ResumeUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(resume, field, value)

    if data.title:
        resume.slug = slugify(data.title)

    resume.version = (resume.version or 1) + 1
    resume.updated_at = datetime.now(timezone.utc)
    await db.flush()
    await db.refresh(resume)
    return resume


@router.delete("/{resume_id}", status_code=204)
async def delete_resume(resume_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    await db.delete(resume)


@router.post("/{resume_id}/duplicate", response_model=ResumeResponse)
async def duplicate_resume(resume_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    orig = result.scalar_one_or_none()
    if not orig:
        raise HTTPException(status_code=404, detail="Resume not found")

    clone = Resume(
        title=f"{orig.title} (Copy)",
        slug=slugify(f"{orig.title}-copy"),
        template_id=orig.template_id,
        personal_info=orig.personal_info,
        summary=orig.summary,
        experience=orig.experience,
        education=orig.education,
        skills=orig.skills,
        projects=orig.projects,
        certifications=orig.certifications,
        languages=orig.languages,
        style_config=orig.style_config,
        target_job_title=orig.target_job_title,
    )
    db.add(clone)
    await db.flush()
    await db.refresh(clone)
    return clone
