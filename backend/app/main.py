from contextlib import asynccontextmanager
from collections import defaultdict
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import time
import traceback

from app.core.config import settings
from app.core.database import init_db
from app.api.endpoints import resumes, ai, exports, imports, cover_letters

logging.basicConfig(level=logging.DEBUG if settings.DEBUG else logging.INFO)
logger = logging.getLogger(__name__)


# ─── Security Headers Middleware ───────────────────────────────
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if not settings.DEBUG:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response


# ─── Rate Limiting Middleware ──────────────────────────────────
class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 60, window: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window = window
        self._hits: dict[str, list[float]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        self._hits[client_ip] = [t for t in self._hits[client_ip] if now - t < self.window]
        if len(self._hits[client_ip]) >= self.max_requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please try again later."},
                headers={"Retry-After": str(self.window)},
            )
        self._hits[client_ip].append(now)
        return await call_next(request)


# ─── App Setup ─────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed_templates()
    yield


app = FastAPI(
    title="ResumeForge",
    version=settings.APP_VERSION,
    description="AI-Powered Resume Builder — Created by Maor Dayan",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error on {request.method} {request.url.path}: {exc}\n{traceback.format_exc()}")
    detail = str(exc) if settings.DEBUG else "An internal error occurred."
    return JSONResponse(status_code=500, content={"detail": detail})


# ─── Routes ────────────────────────────────────────────────────
app.include_router(exports.router, prefix="/api/v1")
app.include_router(resumes.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")
app.include_router(imports.router, prefix="/api/v1")
app.include_router(cover_letters.router, prefix="/api/v1")


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "author": "Maor Dayan",
        "ai": {
            "claude": bool(settings.CLAUDE_API_KEY),
            "gemini": bool(settings.GEMINI_API_KEY),
        },
    }


@app.get("/api/settings")
async def get_settings():
    return {
        "ai_providers": {
            "claude": {"enabled": bool(settings.CLAUDE_API_KEY), "name": "Claude"},
            "gemini": {"enabled": bool(settings.GEMINI_API_KEY), "name": "Gemini"},
        },
    }


# ─── Middleware (order: last added = first executed) ───────────
origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
for extra in ["http://localhost:3000", "http://127.0.0.1:3000"]:
    if extra not in origins:
        origins.append(extra)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware, max_requests=settings.RATE_LIMIT_PER_MINUTE, window=60)


# ─── Template Seeding ──────────────────────────────────────────
async def seed_templates():
    from app.core.database import AsyncSessionLocal
    from app.models import Template
    from sqlalchemy import select

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Template).limit(1))
        if result.scalar_one_or_none():
            return

        templates = [
            Template(id="professional-clean", name="Professional Clean", description="Clean ATS-optimized layout", category="professional", rating=4.8),
            Template(id="modern-minimal", name="Modern Minimal", description="Sleek minimalist design", category="minimal", rating=4.7),
            Template(id="tech-developer", name="Tech Developer", description="Optimized for developers", category="tech", rating=4.8),
            Template(id="executive-premium", name="Executive Premium", description="Sophisticated executive layout", category="executive", rating=4.9),
            Template(id="creative-bold", name="Creative Bold", description="Eye-catching creative design", category="creative", rating=4.6),
            Template(id="cyber-dark", name="Cyber Dark", description="Dark theme for tech pros", category="tech", rating=4.9),
        ]
        for t in templates:
            session.add(t)
        await session.commit()
        logger.info(f"Seeded {len(templates)} templates")
