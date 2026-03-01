import json
import logging
from typing import Optional, Dict, Any, List
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    @staticmethod
    async def _call_claude(prompt: str, system: str = "") -> str:
        try:
            import anthropic
        except ImportError:
            raise RuntimeError("anthropic package not installed. Run: pip install anthropic")

        if not settings.CLAUDE_API_KEY:
            raise RuntimeError("CLAUDE_API_KEY not set in .env")

        client = anthropic.AsyncAnthropic(api_key=settings.CLAUDE_API_KEY)
        msg = await client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=settings.AI_MAX_TOKENS,
            system=system or "You are an expert resume writer and career coach.",
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

    @staticmethod
    async def _call_gemini(prompt: str, system: str = "") -> str:
        try:
            import google.generativeai as genai
        except ImportError:
            raise RuntimeError("google-generativeai package not installed. Run: pip install google-generativeai")

        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY not set in .env")

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-2.0-flash")
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        response = await model.generate_content_async(full_prompt)
        return response.text

    @staticmethod
    async def _call(prompt: str, system: str = "", provider: str = "claude") -> str:
        if provider == "claude":
            return await AIService._call_claude(prompt, system)
        else:
            return await AIService._call_gemini(prompt, system)

    @staticmethod
    async def enhance_content(content: str, section_type: str = "experience",
                              tone: str = "professional", job_title: str = None,
                              provider: str = "claude") -> str:
        system = "You are an expert resume writer. Enhance the following content to be more impactful, quantified, and ATS-friendly. Return ONLY the improved text, no explanations."
        prompt = f"Section: {section_type}\nTone: {tone}\n"
        if job_title:
            prompt += f"Target role: {job_title}\n"
        prompt += f"\nOriginal content:\n{content}\n\nEnhanced version:"
        return await AIService._call(prompt, system, provider)

    @staticmethod
    async def generate_summary(resume_data: Dict[str, Any], provider: str = "claude") -> str:
        system = "You are an expert resume writer. Generate a compelling professional summary. Return ONLY the summary text, 3-4 sentences."
        prompt = f"Generate a professional summary for this resume:\n{json.dumps(resume_data, indent=2, default=str)}"
        return await AIService._call(prompt, system, provider)

    @staticmethod
    async def analyze_ats(resume_data: Dict[str, Any], provider: str = "claude") -> Dict:
        system = """You are an ATS (Applicant Tracking System) expert. Analyze the resume and return a JSON object with:
{"overall_score": 0-100, "sections": {"contact": {"score": 0-100, "feedback": "..."}, "summary": {...}, "experience": {...}, "education": {...}, "skills": {...}}, "keywords_found": [...], "keywords_missing": [...], "suggestions": [...]}
Return ONLY valid JSON."""
        prompt = f"Analyze this resume for ATS compatibility:\n{json.dumps(resume_data, indent=2, default=str)}"
        result = await AIService._call(prompt, system, provider)
        try:
            clean = result.strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0]
            return json.loads(clean)
        except json.JSONDecodeError:
            return {"overall_score": 70, "suggestions": ["AI returned non-JSON response"], "raw": result}

    @staticmethod
    async def generate_cover_letter(resume_data: Dict, company: str, job_title: str,
                                     job_desc: str = None, provider: str = "claude") -> str:
        system = "You are an expert cover letter writer. Write a compelling, personalized cover letter. Return ONLY the letter text."
        prompt = f"Write a cover letter for:\nCompany: {company}\nPosition: {job_title}\n"
        if job_desc:
            prompt += f"Job Description: {job_desc}\n"
        prompt += f"\nResume data:\n{json.dumps(resume_data, indent=2, default=str)}"
        return await AIService._call(prompt, system, provider)
