"""PDF Resume Parser — extracts structured data from resume PDFs.

Two strategies:
1. AI-powered (preferred): Extracts text, sends to Claude/Gemini for structured parsing
2. Regex fallback: When no AI keys available, uses heuristic section detection

The AI approach is far more accurate at putting data in the right fields.
"""
import re
import io
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


def _extract_text(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes."""
    import pdfplumber
    text = ""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text


# ══════════════════════════════════════════════════════════════
#  PUBLIC API
# ══════════════════════════════════════════════════════════════

def parse_resume_pdf(pdf_bytes: bytes) -> Dict[str, Any]:
    """Parse a resume PDF. Uses AI if available, falls back to regex."""
    text = _extract_text(pdf_bytes)
    if not text.strip():
        return _empty_result()

    # Try AI first
    ai_result = _try_ai_parse(text, source="resume")
    if ai_result:
        return ai_result

    # Fallback to regex
    return _regex_parse(text)


def parse_linkedin_pdf(pdf_bytes: bytes) -> Dict[str, Any]:
    """Parse a LinkedIn PDF export. Uses AI if available, falls back to regex."""
    text = _extract_text(pdf_bytes)
    if not text.strip():
        return _empty_result()

    # Try AI first
    ai_result = _try_ai_parse(text, source="linkedin")
    if ai_result:
        return ai_result

    # Fallback to regex
    return _regex_parse(text)


def _empty_result() -> Dict[str, Any]:
    return {
        "personal_info": {}, "summary": "", "experience": [],
        "education": [], "skills": [], "projects": [],
        "certifications": [], "languages": [],
    }


# ══════════════════════════════════════════════════════════════
#  AI-POWERED PARSING (accurate field matching)
# ══════════════════════════════════════════════════════════════

def _try_ai_parse(text: str, source: str = "resume") -> Optional[Dict[str, Any]]:
    """Try to parse using AI. Returns None if AI is unavailable."""
    try:
        from app.core.config import settings
    except Exception:
        return None

    # Try Claude first, then Gemini
    if settings.CLAUDE_API_KEY:
        try:
            return _ai_parse_claude(text, settings.CLAUDE_API_KEY, source)
        except Exception as e:
            logger.warning(f"Claude parse failed: {e}")

    if settings.GEMINI_API_KEY:
        try:
            return _ai_parse_gemini(text, settings.GEMINI_API_KEY, source)
        except Exception as e:
            logger.warning(f"Gemini parse failed: {e}")

    return None


_AI_SYSTEM = """You are a resume parser. Extract structured data from the resume text.
Return ONLY valid JSON with this exact structure (no markdown, no backticks, no explanation):
{
  "personal_info": {
    "first_name": "", "last_name": "", "email": "", "phone": "",
    "location": "", "title": "", "linkedin": "", "github": "", "website": ""
  },
  "summary": "professional summary text or empty string",
  "experience": [
    {
      "company": "", "position": "", "location": "",
      "start_date": "", "end_date": "",
      "description": "brief role description",
      "highlights": ["achievement 1", "achievement 2"]
    }
  ],
  "education": [
    {
      "institution": "", "degree": "", "field_of_study": "",
      "start_date": "", "end_date": "", "gpa": ""
    }
  ],
  "skills": [{"name": "skill1", "level": "intermediate"}],
  "projects": [{"name": "", "description": "", "url": ""}],
  "certifications": [{"name": "", "issuer": "", "date": ""}],
  "languages": [{"name": "", "proficiency": "native|fluent|advanced|intermediate|basic"}]
}

Rules:
- Put each piece of information in the CORRECT field. Do not mix up company/position, degree/institution etc.
- For experience: "position" is the job title, "company" is the employer name. Never swap these.
- For education: "degree" is like "B.Sc." or "Master's", "institution" is the university name, "field_of_study" is the major.
- Skills should be individual technologies/competencies, not paragraphs.
- If a field has no data, use empty string "" or empty array [].
- Dates should be kept as-is from the resume (e.g., "Jan 2020", "2020", "Present").
- Omit empty entries from arrays.
"""


def _ai_parse_claude(text: str, api_key: str, source: str) -> Dict[str, Any]:
    """Parse using Claude (synchronous for simplicity in import flow)."""
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)

    # Truncate to avoid token limits (first 6000 chars is plenty for a resume)
    truncated = text[:6000]
    prompt = f"Parse this {'LinkedIn PDF export' if source == 'linkedin' else 'resume'}:\n\n{truncated}"

    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=_AI_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = msg.content[0].text.strip()
    return _parse_ai_response(raw)


def _ai_parse_gemini(text: str, api_key: str, source: str) -> Dict[str, Any]:
    """Parse using Gemini (synchronous)."""
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    truncated = text[:6000]
    prompt = f"{_AI_SYSTEM}\n\nParse this {'LinkedIn PDF export' if source == 'linkedin' else 'resume'}:\n\n{truncated}"

    response = model.generate_content(prompt)
    raw = response.text.strip()
    return _parse_ai_response(raw)


def _parse_ai_response(raw: str) -> Dict[str, Any]:
    """Parse JSON from AI response, handling markdown fences."""
    # Strip markdown code fences
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]
    raw = raw.strip()

    parsed = json.loads(raw)

    # Validate structure
    result = _empty_result()
    if isinstance(parsed.get("personal_info"), dict):
        result["personal_info"] = parsed["personal_info"]
    if isinstance(parsed.get("summary"), str):
        result["summary"] = parsed["summary"]
    for key in ["experience", "education", "skills", "projects", "certifications", "languages"]:
        if isinstance(parsed.get(key), list):
            result[key] = parsed[key]

    return result


# ══════════════════════════════════════════════════════════════
#  REGEX FALLBACK (when no AI keys)
# ══════════════════════════════════════════════════════════════

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}")
URL_RE = re.compile(r"(?:https?://)?(?:www\.)?(?:linkedin\.com|github\.com)/\S+")
DATE_RE = re.compile(
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|\d{4}\s*[-\u2013]\s*(?:\d{4}|[Pp]resent|[Cc]urrent)"
    r"|(?:0?[1-9]|1[0-2])/\d{4}"
)

SECTION_PATTERNS = {
    "summary": r"(?i)^(?:summary|profile|about|objective|professional\s+summary|career\s+summary)",
    "experience": r"(?i)^(?:experience|work\s+experience|employment|professional\s+experience|work\s+history)",
    "education": r"(?i)^(?:education|academic|qualifications|degrees)",
    "skills": r"(?i)^(?:skills|technical\s+skills|core\s+competencies|technologies|expertise)",
    "projects": r"(?i)^(?:projects|personal\s+projects|portfolio)",
    "certifications": r"(?i)^(?:certifications?|licenses?|credentials)",
    "languages": r"(?i)^(?:languages|language\s+skills)",
}


def _regex_parse(text: str) -> Dict[str, Any]:
    """Fallback regex-based parsing."""
    lines = [l.rstrip() for l in text.splitlines()]
    result = _empty_result()

    # ── Extract contact info from top ──
    for i, line in enumerate(lines[:12]):
        s = line.strip()
        if not s:
            continue

        em = EMAIL_RE.search(s)
        if em and not result["personal_info"].get("email"):
            result["personal_info"]["email"] = em.group()

        ph = PHONE_RE.search(s)
        if ph and not result["personal_info"].get("phone"):
            candidate = ph.group().strip()
            if len(re.sub(r"\D", "", candidate)) >= 7:
                result["personal_info"]["phone"] = candidate

        url = URL_RE.search(s)
        if url:
            u = url.group()
            if "linkedin" in u.lower():
                result["personal_info"]["linkedin"] = u
            elif "github" in u.lower():
                result["personal_info"]["github"] = u

    # Name from first line
    if lines:
        first = lines[0].strip()
        parts = first.split()
        if 1 < len(parts) <= 5 and not EMAIL_RE.search(first):
            result["personal_info"]["first_name"] = parts[0]
            result["personal_info"]["last_name"] = " ".join(parts[1:])

    # ── Split into sections ──
    sections: List[Dict] = []
    current = {"type": "header", "lines": []}

    for line in lines:
        stripped = line.strip()
        matched = None
        for stype, pattern in SECTION_PATTERNS.items():
            if re.match(pattern, stripped):
                matched = stype
                break

        if matched:
            if current["lines"]:
                sections.append(current)
            current = {"type": matched, "lines": []}
        elif stripped:
            current["lines"].append(stripped)

    if current["lines"]:
        sections.append(current)

    # ── Parse sections ──
    for sec in sections:
        slines = [l for l in sec["lines"] if l.strip()]
        stype = sec["type"]

        if stype == "summary":
            result["summary"] = " ".join(slines)

        elif stype == "experience":
            result["experience"] = _parse_exp(slines)

        elif stype == "education":
            result["education"] = _parse_edu(slines)

        elif stype == "skills":
            result["skills"] = _parse_skills(slines)

        elif stype == "projects":
            result["projects"] = _parse_projects(slines)

        elif stype == "certifications":
            result["certifications"] = _parse_certs(slines)

        elif stype == "languages":
            result["languages"] = _parse_langs(slines)

    return result


def _parse_exp(lines: List[str]) -> List[Dict]:
    entries = []
    current: Optional[Dict] = None

    for line in lines:
        has_date = bool(DATE_RE.search(line))
        if has_date and (not current or current.get("position")):
            if current:
                entries.append(current)
            current = {"company": "", "position": "", "start_date": "",
                        "end_date": "", "location": "", "description": "", "highlights": []}
            dm = DATE_RE.search(line)
            if dm:
                dp = re.split(r"\s*[-\u2013]\s*", dm.group())
                current["start_date"] = dp[0].strip() if dp else ""
                current["end_date"] = dp[1].strip() if len(dp) > 1 else ""

            title = DATE_RE.sub("", line).strip(" |,\u2013-")
            for sep in [" at ", " - ", " | ", ", "]:
                if sep in title:
                    parts = title.split(sep, 1)
                    current["position"] = parts[0].strip()
                    current["company"] = parts[1].strip()
                    break
            else:
                current["position"] = title
        elif current:
            clean = re.sub(r"^[\s\u2022\-\u2013*]+", "", line).strip()
            if clean:
                if line.lstrip().startswith(("\u2022", "-", "\u2013", "*")):
                    current["highlights"].append(clean)
                elif not current["company"] and len(clean) < 60 and not DATE_RE.search(clean):
                    current["company"] = clean
                else:
                    current["description"] += (" " if current["description"] else "") + clean

    if current:
        entries.append(current)
    return entries


def _parse_edu(lines: List[str]) -> List[Dict]:
    entries = []
    current: Optional[Dict] = None

    for line in lines:
        is_deg = bool(re.search(r"(?i)(?:B\.?[AS]\.?|M\.?[AS]\.?|Ph\.?D|MBA|Bachelor|Master|Doctor|Diploma)", line))
        has_date = bool(DATE_RE.search(line))

        if is_deg or (has_date and not current):
            if current:
                entries.append(current)
            current = {"institution": "", "degree": "", "field_of_study": "",
                        "start_date": "", "end_date": "", "gpa": ""}
            dm = DATE_RE.search(line)
            if dm:
                dp = re.split(r"\s*[-\u2013]\s*", dm.group())
                current["start_date"] = dp[0].strip() if dp else ""
                current["end_date"] = dp[1].strip() if len(dp) > 1 else ""

            clean = DATE_RE.sub("", line).strip(" |,\u2013-")
            m = re.search(r"(?i)\bin\b", clean)
            if m:
                current["degree"] = clean[:m.start()].strip()
                current["field_of_study"] = clean[m.end():].strip()
            else:
                current["degree"] = clean
        elif current:
            clean = line.strip()
            gm = re.search(r"(?i)GPA[:\s]+(\d+\.?\d*)", clean)
            if gm:
                current["gpa"] = gm.group(1)
            elif not current["institution"]:
                current["institution"] = clean

    if current:
        entries.append(current)
    return entries


def _parse_skills(lines: List[str]) -> List[Dict]:
    skills = []
    for line in lines:
        parts = re.split(r"[,;|\u2022\u00b7]", line)
        for part in parts:
            clean = re.sub(r"^[\s\-\u2013*:]+", "", part).strip()
            if ":" in clean:
                for sp in re.split(r"[,;|]", clean.split(":", 1)[1]):
                    sp = sp.strip()
                    if sp and len(sp) < 50:
                        skills.append({"name": sp, "level": "intermediate"})
            elif clean and len(clean) < 50:
                skills.append({"name": clean, "level": "intermediate"})
    return skills


def _parse_projects(lines: List[str]) -> List[Dict]:
    entries = []
    current: Optional[Dict] = None
    for line in lines:
        clean = line.strip()
        if len(clean) < 60 and not clean.startswith(("\u2022", "-", "*")):
            if current:
                entries.append(current)
            current = {"name": clean, "description": "", "url": ""}
        elif current:
            um = re.search(r"https?://\S+", clean)
            if um:
                current["url"] = um.group()
            else:
                b = re.sub(r"^[\s\u2022\-*]+", "", clean).strip()
                if b:
                    current["description"] += (" " if current["description"] else "") + b
    if current:
        entries.append(current)
    return entries


def _parse_certs(lines: List[str]) -> List[Dict]:
    certs = []
    for line in lines:
        clean = re.sub(r"^[\s\u2022\-*]+", "", line).strip()
        if not clean:
            continue
        parts = re.split(r"\s*[-\u2013,]\s*", clean, maxsplit=1)
        c: Dict[str, str] = {"name": parts[0].strip(), "issuer": "", "date": ""}
        if len(parts) > 1:
            c["issuer"] = parts[1].strip()
        dm = DATE_RE.search(clean)
        if dm:
            c["date"] = dm.group()
        certs.append(c)
    return certs


def _parse_langs(lines: List[str]) -> List[Dict]:
    langs = []
    for line in lines:
        parts = re.split(r"[,;|\u2022\u00b7]", line)
        for part in parts:
            clean = re.sub(r"^[\s\-*]+", "", part).strip()
            if not clean:
                continue
            m = re.match(r"(.+?)\s*\(([^)]+)\)", clean)
            if m:
                langs.append({"name": m.group(1).strip(), "proficiency": m.group(2).strip().lower()})
            elif ":" in clean:
                k, v = clean.split(":", 1)
                langs.append({"name": k.strip(), "proficiency": v.strip().lower()})
            else:
                langs.append({"name": clean, "proficiency": "intermediate"})
    return langs
