import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.config import settings
from app.models import Resume
from app.schemas.schemas import AIEnhanceRequest
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI"])
logger = logging.getLogger(__name__)


@router.post("/enhance")
async def enhance_content(data: AIEnhanceRequest):
    provider = data.provider or ("claude" if settings.CLAUDE_API_KEY else "gemini")
    try:
        result = await AIService.enhance_content(
            content=data.content,
            section_type=data.section_type,
            tone=data.tone,
            job_title=data.job_title,
            provider=provider,
        )
        return {"original": data.content, "enhanced": result, "provider": provider}
    except Exception as e:
        logger.error(f"AI enhance failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="AI enhancement failed. Check your API key configuration.")


@router.post("/ats-score")
async def ats_score(resume_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    resume_data = {
        "personal_info": resume.personal_info or {},
        "summary": resume.summary or "",
        "experience": resume.experience or [],
        "education": resume.education or [],
        "skills": resume.skills or [],
        "target_job_title": resume.target_job_title or "",
    }

    provider = "claude" if settings.CLAUDE_API_KEY else "gemini"
    try:
        score_data = await AIService.analyze_ats(resume_data, provider)
        resume.ats_score = score_data.get("overall_score")
        resume.ats_details = score_data
        await db.flush()
        return score_data
    except Exception as e:
        raise HTTPException(status_code=500, detail="AI operation failed. Check your API key configuration.")


@router.post("/generate-summary")
async def generate_summary(resume_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    resume_data = {
        "personal_info": resume.personal_info or {},
        "experience": resume.experience or [],
        "education": resume.education or [],
        "skills": resume.skills or [],
        "target_job_title": resume.target_job_title or "",
    }

    provider = "claude" if settings.CLAUDE_API_KEY else "gemini"
    try:
        summary = await AIService.generate_summary(resume_data, provider)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail="AI operation failed. Check your API key configuration.")
