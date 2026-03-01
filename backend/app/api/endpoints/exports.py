from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.core.database import get_db
from app.models import Resume
from app.services.export_service import ExportService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Export"])
export_svc = ExportService()


@router.post("/resumes/{resume_id}/export")
async def export_resume(
    resume_id: str,
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
):
    if format not in ("pdf", "docx", "json"):
        raise HTTPException(status_code=400, detail="Format must be pdf, docx, or json")

    result = await db.execute(select(Resume).where(Resume.id == resume_id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    data = {
        "personal_info": resume.personal_info or {},
        "summary": resume.summary or "",
        "experience": resume.experience or [],
        "education": resume.education or [],
        "skills": resume.skills or [],
        "projects": resume.projects or [],
        "certifications": resume.certifications or [],
        "languages": resume.languages or [],
        "awards": resume.awards or [],
        "style_config": resume.style_config or {},
    }

    try:
        if format == "pdf":
            path = await export_svc.export_pdf(data, resume.template_id)
            media = "application/pdf"
        elif format == "docx":
            path = await export_svc.export_docx(data, resume.template_id)
            media = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        else:
            path = await export_svc.export_json(data, resume.template_id)
            media = "application/json"

        filename = _safe_filename(resume.title or "resume", format)
        return FileResponse(path, media_type=media, filename=filename)
    except Exception as e:
        logger.exception(f"Export failed for resume {resume_id}")
        raise HTTPException(status_code=500, detail="Export failed. Please try again.")


def _safe_filename(title: str, ext: str) -> str:
    """Sanitize filename — strip path separators and dangerous chars."""
    import re
    safe = re.sub(r'[^\w\s\-.]', '', title.replace(' ', '_'))[:100]
    return f"{safe or 'resume'}.{ext}"


@router.get("/templates")
async def list_templates(db: AsyncSession = Depends(get_db)):
    """List available resume templates. Separate path to avoid /resumes/{id} conflict."""
    from app.models import Template
    result = await db.execute(select(Template).where(Template.is_active == True))
    return [
        {"id": t.id, "name": t.name, "description": t.description,
         "category": t.category, "is_premium": False}
        for t in result.scalars().all()
    ]
