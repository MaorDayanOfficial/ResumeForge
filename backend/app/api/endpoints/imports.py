from fastapi import APIRouter, HTTPException, UploadFile, File

from app.services.import_service import parse_resume_pdf, parse_linkedin_pdf
from app.core.config import settings

router = APIRouter(prefix="/import", tags=["Import"])

MAX_SIZE = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024  # bytes


@router.post("/resume-pdf")
async def import_resume_pdf(file: UploadFile = File(...)):
    """Import a general resume PDF — extracts all sections."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files accepted")

    content = await file.read()
    if len(content) < 100:
        raise HTTPException(status_code=400, detail="File appears empty or too small")
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit")

    try:
        parsed = parse_resume_pdf(content)
        return {"data": parsed, "source": "resume_pdf"}
    except Exception:
        raise HTTPException(status_code=422, detail="Failed to parse PDF. Ensure it contains selectable text.")


@router.post("/linkedin-pdf")
async def import_linkedin_pdf(file: UploadFile = File(...)):
    """Import a LinkedIn PDF export — uses LinkedIn-specific section detection."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files accepted")

    content = await file.read()
    if len(content) < 100:
        raise HTTPException(status_code=400, detail="File appears empty or too small")
    if len(content) > MAX_SIZE:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit")

    try:
        parsed = parse_linkedin_pdf(content)
        return {"data": parsed, "source": "linkedin_pdf"}
    except Exception:
        raise HTTPException(status_code=422, detail="Failed to parse LinkedIn PDF. Ensure it's a valid LinkedIn export.")
