"""Premium resume export — 6 distinct PDF templates, DOCX, JSON.

Templates:
  - professional-clean: White, ATS-optimized, single column
  - cyber-dark: Dark background, cyan accent sidebar (like premium cyber CV)
  - modern-minimal: Light, spacious, subtle accent bar
  - tech-developer: Dark header band, skill badges, clean body
  - executive-premium: Elegant navy header, serif-feel spacing
  - creative-bold: Colorful accent sidebar, modern layout

All PDF via fpdf2 (pure Python, zero system deps).
"""
import uuid
import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from app.core.config import settings

logger = logging.getLogger(__name__)
OUT = Path(settings.UPLOAD_DIR) / "exports"


def _ensure():
    OUT.mkdir(parents=True, exist_ok=True)
    # Cleanup exports older than 1 hour
    import time
    try:
        cutoff = time.time() - 3600
        for f in OUT.iterdir():
            if f.is_file() and f.stat().st_mtime < cutoff:
                f.unlink(missing_ok=True)
    except Exception:
        pass


def _s(text) -> str:
    if not text:
        return ""
    return str(text).encode("latin-1", errors="replace").decode("latin-1")


def _contact_list(pi: dict) -> list:
    out = []
    for k in ["email", "phone", "location", "linkedin", "github", "website"]:
        v = (pi.get(k) or "").strip()
        if v:
            for p in ["https://www.", "http://www.", "https://", "http://"]:
                v = v.replace(p, "")
            out.append(v)
    return out


def _skill_names(skills: list) -> list:
    return [s.get("name", s) if isinstance(s, dict) else str(s) for s in (skills or [])]


# ══════════════════════════════════════════════════════════════
#  MAIN SERVICE
# ══════════════════════════════════════════════════════════════

class ExportService:

    TEMPLATES = {
        "professional-clean": "_pdf_professional",
        "modern-minimal": "_pdf_modern",
        "tech-developer": "_pdf_tech",
        "executive-premium": "_pdf_executive",
        "creative-bold": "_pdf_creative",
        "cyber-dark": "_pdf_cyber_dark",
    }

    async def export_pdf(self, data: Dict[str, Any], template_id: str = "professional-clean") -> str:
        from fpdf import FPDF
        _ensure()

        method_name = self.TEMPLATES.get(template_id, "_pdf_professional")
        method = getattr(self, method_name)
        return method(data)

    # ──────────────────────────────────────────────────────────
    #  1. PROFESSIONAL CLEAN  (white, ATS-friendly, single col)
    # ──────────────────────────────────────────────────────────

    def _pdf_professional(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_margins(12, 10, 12)
        pdf.set_y(10)
        LM, W = 12, 186

        BLACK, ACCENT, TEXT, MUTED, LINE = (25,25,35), (55,48,163), (50,50,60), (100,100,115), (200,200,210)

        def heading(t):
            pdf.ln(1.5); pdf.set_font("Helvetica","B",8.5); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=4,text=_s(t.upper()),new_x="LMARGIN",new_y="NEXT")
            pdf.set_draw_color(*LINE); pdf.line(LM,pdf.get_y(),LM+W,pdf.get_y()); pdf.ln(1.2)

        def body(s, bold=False, sz=8):
            if not s: return
            pdf.set_font("Helvetica","B" if bold else "",sz); pdf.set_text_color(*TEXT)
            pdf.multi_cell(w=W,h=3.5,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def muted(s, sz=7):
            if not s: return
            pdf.set_font("Helvetica","",sz); pdf.set_text_color(*MUTED)
            pdf.multi_cell(w=W,h=3,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def bullet(s):
            if not s or not s.strip(): return
            pdf.set_font("Helvetica","",7.5); pdf.set_text_color(*TEXT)
            pdf.set_x(LM+3); pdf.multi_cell(w=W-3,h=3.2,text=_s("- "+s.strip()),new_x="LMARGIN",new_y="NEXT")

        def title_dates(t, d):
            if d:
                pdf.set_font("Helvetica","",7); dw=pdf.get_string_width(_s(d))+2
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W-dw,h=3.8,text=_s(t))
                pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
                pdf.cell(w=dw,h=3.8,text=_s(d),align="R",new_x="LMARGIN",new_y="NEXT")
            else:
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W,h=3.8,text=_s(t),new_x="LMARGIN",new_y="NEXT")

        # Header
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_font("Helvetica","B",16); pdf.set_text_color(*BLACK)
            pdf.cell(w=W,h=7,text=_s(name),new_x="LMARGIN",new_y="NEXT",align="C")
        if pi.get("title"):
            pdf.set_font("Helvetica","",9); pdf.set_text_color(*MUTED)
            pdf.cell(w=W,h=4,text=_s(pi["title"]),new_x="LMARGIN",new_y="NEXT",align="C")
        contacts = _contact_list(pi)
        if contacts:
            pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
            pdf.cell(w=W,h=3.5,text=_s(" | ".join(contacts)),new_x="LMARGIN",new_y="NEXT",align="C")
        pdf.ln(1)

        self._render_body_sections(pdf, data, heading, body, muted, bullet, title_dates, LM, W)

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path))
        return str(path)

    # ──────────────────────────────────────────────────────────
    #  2. CYBER DARK  (dark bg, cyan accent, sidebar)
    # ──────────────────────────────────────────────────────────

    def _pdf_cyber_dark(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=False)
        pdf.add_page()
        pdf.set_margins(0, 0, 0)

        PW, PH = 210, 297
        SW = 62
        MW = PW - SW

        BG = (18, 18, 32)
        SB = (12, 12, 24)
        ACCENT = (0, 200, 200)
        WHITE = (235, 238, 248)
        MUTED = (140, 145, 165)
        BODY_CLR = (175, 180, 200)
        BADGE_BG = (30, 30, 55)
        BADGE_BD = (50, 50, 80)

        # Backgrounds
        pdf.set_fill_color(*BG); pdf.rect(0, 0, PW, PH, "F")
        pdf.set_fill_color(*SB); pdf.rect(0, 0, SW, PH, "F")

        sx, sy = 6, 12
        SBW = SW - 14  # sidebar usable width (62 - 6 - 8 = 48)

        # ── SIDEBAR (l_margin = sx for wrapping) ──
        pdf.l_margin = sx

        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_xy(sx, sy); pdf.set_font("Helvetica","B",11); pdf.set_text_color(*WHITE)
            pdf.cell(SBW, 5, _s(name), align="C"); sy += 7

        if pi.get("title"):
            pdf.set_xy(sx, sy); pdf.set_font("Helvetica","",5.5); pdf.set_text_color(*ACCENT)
            pdf.multi_cell(SBW, 3, _s(pi["title"].upper()), align="C")
            sy = pdf.get_y() + 3

        # Accent line
        pdf.set_draw_color(*ACCENT); pdf.set_line_width(0.3)
        pdf.line(sx+5, sy, SW-6, sy); sy += 5

        def sb_head(text, y):
            pdf.set_xy(sx, y); pdf.set_font("Helvetica","B",6.5); pdf.set_text_color(*ACCENT)
            pdf.cell(SBW, 4, _s(text)); return y+5

        def sb_item(text, y):
            pdf.set_xy(sx+1, y); pdf.set_font("Helvetica","",5.5); pdf.set_text_color(*MUTED)
            pdf.cell(SBW-2, 3.2, _s(text)); return y+3.8

        # Contact
        sy = sb_head("CONTACT", sy)
        for k in ["email","phone","location","linkedin","github","website"]:
            v = (pi.get(k) or "").strip()
            if v:
                for p in ["https://www.","http://www.","https://","http://"]: v=v.replace(p,"")
                sy = sb_item(v, sy)
        sy += 4

        # Skills — full-width badges, no clipping
        skills = _skill_names(data.get("skills"))
        if skills:
            sy = sb_head("SKILLS", sy)
            for sk in skills:
                if sy > 256: break
                pdf.set_font("Helvetica","",5)
                txt = _s(sk)
                tw = pdf.get_string_width(txt) + 5
                # Use full sidebar width if text is wider than badge
                bw = min(tw, SBW)
                pdf.set_fill_color(*BADGE_BG); pdf.set_draw_color(*BADGE_BD)
                pdf.rect(sx+1, sy, bw, 4.5, "DF")
                pdf.set_xy(sx+3, sy+0.5); pdf.set_text_color(*WHITE)
                # Use multi_cell to prevent clipping — wraps if needed
                if tw > SBW:
                    pdf.multi_cell(SBW-4, 3.5, txt)
                    sy = pdf.get_y() + 1
                else:
                    pdf.cell(bw-4, 3.5, txt)
                    sy += 5.5
            sy += 3

        # Languages
        langs = data.get("languages") or []
        if langs and sy < 256:
            sy = sb_head("LANGUAGES", sy)
            for l in langs:
                n = l.get("name",""); p = l.get("proficiency","")
                text = f"{n} ({p})" if p else n
                sy = sb_item(text, sy)
            sy += 4

        # Certs
        certs = data.get("certifications") or []
        if certs and sy < 268:
            sy = sb_head("CERTIFICATIONS", sy)
            for c in certs:
                if sy > 280: break
                pdf.set_xy(sx+1, sy); pdf.set_font("Helvetica","",5)
                pdf.set_text_color(80,200,200); pdf.cell(3, 3, _s(">"))
                cert_line = c.get("name","")
                issuer = c.get("issuer",""); cdate = c.get("date","")
                if issuer: cert_line += f" - {issuer}"
                if cdate: cert_line += f" ({cdate})"
                pdf.set_text_color(180,185,200)
                pdf.l_margin = sx + 4
                pdf.multi_cell(SBW-6, 3, _s(cert_line))
                sy = pdf.get_y() + 1
                pdf.l_margin = sx

        # Education in sidebar
        edu = data.get("education") or []
        if edu and sy < 266:
            sy += 2; sy = sb_head("EDUCATION", sy)
            for ed in edu:
                if sy > 278: break
                deg = ed.get("degree",""); fld = ed.get("field_of_study","")
                if fld and deg: deg = f"{deg} in {fld}"
                elif fld: deg = fld
                pdf.l_margin = sx + 1
                pdf.set_xy(sx+1, sy); pdf.set_font("Helvetica","B",5.5); pdf.set_text_color(*WHITE)
                pdf.multi_cell(SBW-2, 3, _s(deg)); sy = pdf.get_y()+0.5
                inst = ed.get("institution","")
                sd = ed.get("start_date",""); ed_d = ed.get("end_date","")
                dates = f"{sd}-{ed_d}".strip("-") if (sd or ed_d) else ""
                gpa = ed.get("gpa","")
                meta = inst
                if dates: meta += f" | {dates}" if meta else dates
                if gpa: meta += f" | GPA: {gpa}" if meta else f"GPA: {gpa}"
                if meta:
                    pdf.set_xy(sx+1, sy); pdf.set_font("Helvetica","",5); pdf.set_text_color(*MUTED)
                    pdf.cell(SBW-2, 3, _s(meta)); sy += 4
                sy += 2
            pdf.l_margin = sx

        # ── MAIN CONTENT ──
        # CRITICAL: set l_margin so multi_cell wraps to main area, not sidebar
        mx = SW + 8
        my = 12
        pdf.l_margin = mx

        # Name in main
        if name:
            pdf.set_xy(mx, my); pdf.set_font("Helvetica","B",18); pdf.set_text_color(*WHITE)
            pdf.cell(MW-16, 8, _s(name)); my += 9

        if pi.get("title"):
            pdf.set_xy(mx, my); pdf.set_font("Helvetica","B",6); pdf.set_text_color(*ACCENT)
            pdf.multi_cell(MW-16, 3, _s(pi["title"].upper()))
            my = pdf.get_y() + 3

        MCW = MW - 16  # main content width

        def main_head(text, y):
            pdf.set_draw_color(*ACCENT); pdf.set_line_width(0.3)
            pdf.set_xy(mx, y); pdf.set_font("Helvetica","B",7); pdf.set_text_color(*ACCENT)
            pdf.cell(MCW, 4, _s("// "+text.upper())); y += 5
            pdf.line(mx, y, mx+MCW, y); return y+2.5

        # Summary
        summary = (data.get("summary") or "").strip()
        if summary:
            my = main_head("PROFILE", my)
            pdf.set_xy(mx, my); pdf.set_font("Helvetica","",7); pdf.set_text_color(*BODY_CLR)
            pdf.multi_cell(MCW, 3.5, _s(summary)); my = pdf.get_y()+3

        # Experience
        experience = data.get("experience") or []
        if experience:
            my = main_head("EXPERIENCE", my)
            for i, exp in enumerate(experience):
                if my > 275: break
                pos = exp.get("position",""); co = exp.get("company","")
                sd = exp.get("start_date",""); ed = exp.get("end_date","")
                dates = f"{sd} - {ed}".strip(" -") if (sd or ed) else ""

                # Title + dates
                pdf.set_xy(mx, my)
                if dates:
                    pdf.set_font("Helvetica","",6); dw = pdf.get_string_width(_s(dates))+2
                    pdf.set_font("Helvetica","B",7.5); pdf.set_text_color(*WHITE)
                    pdf.cell(MCW-dw, 4, _s(pos))
                    pdf.set_font("Helvetica","",6); pdf.set_text_color(*MUTED)
                    pdf.cell(dw, 4, _s(dates), align="R")
                else:
                    pdf.set_font("Helvetica","B",7.5); pdf.set_text_color(*WHITE)
                    pdf.cell(MCW, 4, _s(pos))
                my += 4

                # Company
                if co:
                    pdf.set_xy(mx, my); pdf.set_font("Helvetica","B",6); pdf.set_text_color(*ACCENT)
                    pdf.cell(MCW, 3.5, _s(co)); my += 3.5

                loc = (exp.get("location") or "").strip()
                if loc:
                    pdf.set_xy(mx, my); pdf.set_font("Helvetica","",5.5); pdf.set_text_color(*MUTED)
                    pdf.cell(MCW, 3, _s(loc)); my += 3

                # Description
                desc = (exp.get("description") or "").strip()
                if desc:
                    pdf.set_xy(mx, my); pdf.set_font("Helvetica","",6.5); pdf.set_text_color(*BODY_CLR)
                    pdf.multi_cell(MCW, 3, _s(desc)); my = pdf.get_y()+0.5

                # Highlights
                for hl in (exp.get("highlights") or []):
                    if not hl or not hl.strip() or my > 280: continue
                    pdf.set_xy(mx+2, my); pdf.set_font("Helvetica","",6)
                    pdf.set_text_color(80,200,200); pdf.cell(3, 3, _s(">"))
                    pdf.set_text_color(*BODY_CLR)
                    # Ensure multi_cell wraps to mx+5, not mx
                    old_lm = pdf.l_margin
                    pdf.l_margin = mx + 5
                    pdf.multi_cell(MCW-7, 3, _s(hl.strip())); my = pdf.get_y()+0.5
                    pdf.l_margin = old_lm

                my += 2

        # Projects (in main if space)
        projects = data.get("projects") or []
        if projects and my < 265:
            my = main_head("PROJECTS", my)
            for proj in projects:
                if my > 280: break
                pn = proj.get("name",""); pd = (proj.get("description","") or "").strip()
                pdf.set_xy(mx, my); pdf.set_font("Helvetica","B",7); pdf.set_text_color(*WHITE)
                pdf.cell(MCW, 3.5, _s(pn)); my += 4
                if pd:
                    pdf.set_xy(mx, my); pdf.set_font("Helvetica","",6); pdf.set_text_color(*BODY_CLR)
                    pdf.multi_cell(MCW, 3, _s(pd)); my = pdf.get_y()+1

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path))
        return str(path)

    # ──────────────────────────────────────────────────────────
    #  3. MODERN MINIMAL  (light, subtle accent bar)
    # ──────────────────────────────────────────────────────────

    def _pdf_modern(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_margins(14, 10, 14)
        pdf.set_y(10)
        LM, W = 14, 182

        # Accent top bar
        pdf.set_fill_color(16, 185, 129)  # emerald
        pdf.rect(0, 0, 210, 3, "F")

        BLACK, ACCENT, TEXT, MUTED, LINE = (20,20,30),(16,185,129),(45,45,55),(110,110,125),(230,230,235)

        def heading(t):
            pdf.ln(2); pdf.set_font("Helvetica","B",9); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=4.5,text=_s(t),new_x="LMARGIN",new_y="NEXT")
            pdf.set_draw_color(*ACCENT); pdf.set_line_width(0.4)
            pdf.line(LM, pdf.get_y(), LM+20, pdf.get_y()); pdf.ln(1.5)

        def body(s, bold=False, sz=8):
            if not s: return
            pdf.set_font("Helvetica","B" if bold else "",sz); pdf.set_text_color(*TEXT)
            pdf.multi_cell(w=W,h=3.5,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def muted_t(s, sz=7):
            if not s: return
            pdf.set_font("Helvetica","",sz); pdf.set_text_color(*MUTED); pdf.multi_cell(w=W,h=3,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def bullet(s):
            if not s: return
            pdf.set_font("Helvetica","",7.5); pdf.set_text_color(*TEXT)
            pdf.set_x(LM+3); pdf.multi_cell(w=W-3,h=3.2,text=_s("- "+s.strip()),new_x="LMARGIN",new_y="NEXT")

        def title_dates(t, d):
            if d:
                pdf.set_font("Helvetica","",7); dw=pdf.get_string_width(_s(d))+2
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W-dw,h=3.8,text=_s(t))
                pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
                pdf.cell(w=dw,h=3.8,text=_s(d),align="R",new_x="LMARGIN",new_y="NEXT")
            else:
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W,h=3.8,text=_s(t),new_x="LMARGIN",new_y="NEXT")

        # Header
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_font("Helvetica","B",20); pdf.set_text_color(*BLACK)
            pdf.cell(w=W,h=9,text=_s(name),new_x="LMARGIN",new_y="NEXT")
        if pi.get("title"):
            pdf.set_font("Helvetica","",10); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=5,text=_s(pi["title"]),new_x="LMARGIN",new_y="NEXT")
        contacts = _contact_list(pi)
        if contacts:
            pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
            pdf.cell(w=W,h=4,text=_s(" | ".join(contacts)),new_x="LMARGIN",new_y="NEXT")
        pdf.ln(1)

        self._render_body_sections(pdf, data, heading, body, muted_t, bullet, title_dates, LM, W)

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path)); return str(path)

    # ──────────────────────────────────────────────────────────
    #  4. TECH DEVELOPER  (dark header band, badges)
    # ──────────────────────────────────────────────────────────

    def _pdf_tech(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_margins(12, 0, 12)
        LM, W = 12, 186

        # Dark header band
        pdf.set_fill_color(15, 23, 42)  # slate-900
        pdf.rect(0, 0, 210, 36, "F")
        pdf.set_fill_color(34, 197, 94)  # green-500 accent line
        pdf.rect(0, 36, 210, 1.5, "F")

        pdf.set_y(8)
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_font("Courier","B",18); pdf.set_text_color(240,240,250)
            pdf.cell(w=W,h=8,text=_s(f"> {name}"),new_x="LMARGIN",new_y="NEXT")
        if pi.get("title"):
            pdf.set_font("Helvetica","",9); pdf.set_text_color(34,197,94)
            pdf.cell(w=W,h=4,text=_s(pi["title"]),new_x="LMARGIN",new_y="NEXT")
        contacts = _contact_list(pi)
        if contacts:
            pdf.set_font("Courier","",6.5); pdf.set_text_color(148,163,184)
            pdf.cell(w=W,h=4,text=_s(" // ".join(contacts)),new_x="LMARGIN",new_y="NEXT")

        pdf.set_y(41)
        BLACK, ACCENT, TEXT, MUTED, LINE = (15,23,42),(34,197,94),(40,40,50),(100,116,139),(226,232,240)

        def heading(t):
            pdf.ln(1.5); pdf.set_font("Courier","B",8.5); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=4,text=_s(f"## {t}"),new_x="LMARGIN",new_y="NEXT")
            pdf.set_draw_color(*LINE); pdf.line(LM,pdf.get_y(),LM+W,pdf.get_y()); pdf.ln(1.2)

        def body(s, bold=False, sz=8):
            if not s: return
            pdf.set_font("Helvetica","B" if bold else "",sz); pdf.set_text_color(*TEXT)
            pdf.multi_cell(w=W,h=3.5,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def muted_t(s, sz=7):
            if not s: return
            pdf.set_font("Helvetica","",sz); pdf.set_text_color(*MUTED); pdf.multi_cell(w=W,h=3,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def bullet(s):
            if not s: return
            pdf.set_font("Helvetica","",7.5); pdf.set_text_color(*TEXT)
            pdf.set_x(LM+3); pdf.multi_cell(w=W-3,h=3.2,text=_s("- "+s.strip()),new_x="LMARGIN",new_y="NEXT")

        def title_dates(t, d):
            if d:
                pdf.set_font("Helvetica","",7); dw=pdf.get_string_width(_s(d))+2
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W-dw,h=3.8,text=_s(t))
                pdf.set_font("Courier","",7); pdf.set_text_color(*MUTED)
                pdf.cell(w=dw,h=3.8,text=_s(d),align="R",new_x="LMARGIN",new_y="NEXT")
            else:
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W,h=3.8,text=_s(t),new_x="LMARGIN",new_y="NEXT")

        self._render_body_sections(pdf, data, heading, body, muted_t, bullet, title_dates, LM, W)

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path)); return str(path)

    # ──────────────────────────────────────────────────────────
    #  5. EXECUTIVE PREMIUM  (navy header, elegant)
    # ──────────────────────────────────────────────────────────

    def _pdf_executive(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_margins(16, 0, 16)
        LM, W = 16, 178

        # Navy header
        pdf.set_fill_color(30, 41, 59)
        pdf.rect(0, 0, 210, 32, "F")
        # Gold line
        pdf.set_fill_color(217, 170, 66)
        pdf.rect(0, 32, 210, 0.8, "F")

        pdf.set_y(8)
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_font("Helvetica","B",20); pdf.set_text_color(255,255,255)
            pdf.cell(w=W,h=8,text=_s(name),new_x="LMARGIN",new_y="NEXT",align="C")
        if pi.get("title"):
            pdf.set_font("Helvetica","",9); pdf.set_text_color(217,170,66)
            pdf.cell(w=W,h=5,text=_s(pi["title"]),new_x="LMARGIN",new_y="NEXT",align="C")
        contacts = _contact_list(pi)
        if contacts:
            pdf.set_font("Helvetica","",7); pdf.set_text_color(180,195,215)
            pdf.cell(w=W,h=4,text=_s(" | ".join(contacts)),new_x="LMARGIN",new_y="NEXT",align="C")

        pdf.set_y(37)
        BLACK, ACCENT, TEXT, MUTED, LINE = (30,41,59),(163,123,38),(45,45,55),(110,110,125),(217,170,66)

        def heading(t):
            pdf.ln(2); pdf.set_font("Helvetica","B",9); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=4.5,text=_s(t.upper()),new_x="LMARGIN",new_y="NEXT")
            pdf.set_draw_color(*LINE); pdf.set_line_width(0.3)
            pdf.line(LM,pdf.get_y(),LM+W,pdf.get_y()); pdf.ln(1.5)

        def body(s, bold=False, sz=8):
            if not s: return
            pdf.set_font("Helvetica","B" if bold else "",sz); pdf.set_text_color(*TEXT)
            pdf.multi_cell(w=W,h=3.5,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def muted_t(s, sz=7):
            if not s: return
            pdf.set_font("Helvetica","",sz); pdf.set_text_color(*MUTED); pdf.multi_cell(w=W,h=3,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def bullet(s):
            if not s: return
            pdf.set_font("Helvetica","",7.5); pdf.set_text_color(*TEXT)
            pdf.set_x(LM+3); pdf.multi_cell(w=W-3,h=3.2,text=_s("- "+s.strip()),new_x="LMARGIN",new_y="NEXT")

        def title_dates(t, d):
            if d:
                pdf.set_font("Helvetica","",7); dw=pdf.get_string_width(_s(d))+2
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(30,41,59)
                pdf.cell(w=W-dw,h=3.8,text=_s(t))
                pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
                pdf.cell(w=dw,h=3.8,text=_s(d),align="R",new_x="LMARGIN",new_y="NEXT")
            else:
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(30,41,59)
                pdf.cell(w=W,h=3.8,text=_s(t),new_x="LMARGIN",new_y="NEXT")

        self._render_body_sections(pdf, data, heading, body, muted_t, bullet, title_dates, LM, W)

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path)); return str(path)

    # ──────────────────────────────────────────────────────────
    #  6. CREATIVE BOLD  (left accent sidebar stripe)
    # ──────────────────────────────────────────────────────────

    def _pdf_creative(self, data: Dict) -> str:
        from fpdf import FPDF
        pi = data.get("personal_info") or {}
        pdf = FPDF(unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=10)
        pdf.add_page()
        pdf.set_margins(18, 10, 12)
        LM, W = 18, 180

        # Left accent stripe
        pdf.set_fill_color(219, 39, 119)  # pink-600
        pdf.rect(0, 0, 6, 297, "F")

        BLACK, ACCENT, TEXT, MUTED, LINE = (25,25,35),(219,39,119),(50,50,60),(110,110,125),(240,240,245)

        pdf.set_y(12)
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            pdf.set_font("Helvetica","B",20); pdf.set_text_color(*BLACK)
            pdf.cell(w=W,h=9,text=_s(name),new_x="LMARGIN",new_y="NEXT")
        if pi.get("title"):
            pdf.set_font("Helvetica","",10); pdf.set_text_color(*ACCENT)
            pdf.cell(w=W,h=5,text=_s(pi["title"]),new_x="LMARGIN",new_y="NEXT")
        contacts = _contact_list(pi)
        if contacts:
            pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
            pdf.cell(w=W,h=4,text=_s(" | ".join(contacts)),new_x="LMARGIN",new_y="NEXT")
        pdf.ln(1)

        def heading(t):
            pdf.ln(1.5); pdf.set_fill_color(219,39,119)
            pdf.set_font("Helvetica","B",8.5); pdf.set_text_color(255,255,255)
            pdf.cell(w=pdf.get_string_width(_s(t.upper()))+6,h=5,text=_s(" "+t.upper()),fill=True,new_x="LMARGIN",new_y="NEXT")
            pdf.ln(1.5)

        def body(s, bold=False, sz=8):
            if not s: return
            pdf.set_font("Helvetica","B" if bold else "",sz); pdf.set_text_color(*TEXT)
            pdf.multi_cell(w=W,h=3.5,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def muted_t(s, sz=7):
            if not s: return
            pdf.set_font("Helvetica","",sz); pdf.set_text_color(*MUTED); pdf.multi_cell(w=W,h=3,text=_s(s),new_x="LMARGIN",new_y="NEXT")

        def bullet(s):
            if not s: return
            pdf.set_font("Helvetica","",7.5); pdf.set_text_color(*TEXT)
            pdf.set_x(LM+3); pdf.multi_cell(w=W-3,h=3.2,text=_s("- "+s.strip()),new_x="LMARGIN",new_y="NEXT")

        def title_dates(t, d):
            if d:
                pdf.set_font("Helvetica","",7); dw=pdf.get_string_width(_s(d))+2
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W-dw,h=3.8,text=_s(t))
                pdf.set_font("Helvetica","",7); pdf.set_text_color(*MUTED)
                pdf.cell(w=dw,h=3.8,text=_s(d),align="R",new_x="LMARGIN",new_y="NEXT")
            else:
                pdf.set_font("Helvetica","B",8); pdf.set_text_color(*BLACK)
                pdf.cell(w=W,h=3.8,text=_s(t),new_x="LMARGIN",new_y="NEXT")

        self._render_body_sections(pdf, data, heading, body, muted_t, bullet, title_dates, LM, W)

        path = OUT / f"{uuid.uuid4()}.pdf"
        pdf.output(str(path)); return str(path)

    # ──────────────────────────────────────────────────────────
    #  SHARED: render body sections (used by single-column tpls)
    # ──────────────────────────────────────────────────────────

    def _render_body_sections(self, pdf, data, heading, body, muted, bullet, title_dates, LM, W):
        summary = (data.get("summary") or "").strip()
        if summary:
            heading("Summary"); body(summary, sz=7.5)

        experience = data.get("experience") or []
        if experience:
            heading("Experience")
            for i, exp in enumerate(experience):
                pos = exp.get("position",""); co = exp.get("company","")
                sd = exp.get("start_date",""); ed = exp.get("end_date","")
                dates = f"{sd} - {ed}".strip(" -") if (sd or ed) else ""
                title_line = pos
                if co: title_line += f" | {co}"
                title_dates(title_line, dates)
                loc = (exp.get("location","") or "").strip()
                if loc: muted(loc, sz=6.5)
                desc = (exp.get("description","") or "").strip()
                if desc: body(desc, sz=7.5)
                for hl in (exp.get("highlights") or []): bullet(hl)
                if i < len(experience)-1: pdf.ln(1.5)

        education = data.get("education") or []
        if education:
            heading("Education")
            for edu in education:
                deg = edu.get("degree",""); fld = edu.get("field_of_study","")
                if fld and deg: deg = f"{deg} in {fld}"
                elif fld: deg = fld
                inst = edu.get("institution","")
                sd = edu.get("start_date",""); ed = edu.get("end_date","")
                dates = f"{sd} - {ed}".strip(" -") if (sd or ed) else ""
                gpa = edu.get("gpa","")
                line = deg
                if inst: line += f" | {inst}"
                if gpa: line += f" (GPA: {gpa})"
                title_dates(line, dates); pdf.ln(0.5)

        skills = _skill_names(data.get("skills"))
        if skills:
            heading("Skills"); body(", ".join(skills), sz=7.5)

        projects = data.get("projects") or []
        if projects:
            heading("Projects")
            for proj in projects:
                pn = proj.get("name",""); pd = (proj.get("description","") or "").strip()
                pu = proj.get("url","")
                line = pn
                if pu: line += f" - {pu}"
                body(line, bold=True, sz=7.5)
                if pd: body(pd, sz=7); pdf.ln(0.5)

        certs = data.get("certifications") or []
        if certs:
            heading("Certifications")
            for c in certs:
                line = c.get("name","")
                if c.get("issuer"): line += f" - {c['issuer']}"
                if c.get("date"): line += f" ({c['date']})"
                body(line, sz=7.5)

        langs = data.get("languages") or []
        if langs:
            heading("Languages")
            parts = [f"{l.get('name','')} ({l.get('proficiency','')})" if l.get('proficiency') else l.get('name','') for l in langs]
            body(" | ".join(parts), sz=7.5)

    # ══════════════════════════════════════════════════════════
    #  DOCX / JSON (unchanged)
    # ══════════════════════════════════════════════════════════

    async def export_docx(self, data: Dict[str, Any], template_id: str = "") -> str:
        from docx import Document
        from docx.shared import Pt, Cm, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        _ensure()
        doc = Document()
        for sec in doc.sections:
            sec.top_margin=Cm(1.0); sec.bottom_margin=Cm(1.0)
            sec.left_margin=Cm(1.3); sec.right_margin=Cm(1.3)

        pi = data.get("personal_info") or {}
        name = f"{pi.get('first_name','')} {pi.get('last_name','')}".strip()
        if name:
            h = doc.add_heading(name, level=0); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if pi.get("title"):
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(pi["title"]).font.size = Pt(11)
        contacts = [pi.get(k) for k in ["email","phone","location","linkedin","github","website"] if pi.get(k)]
        if contacts:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(" | ".join(contacts)).font.size = Pt(8)

        if data.get("summary"):
            doc.add_heading("Summary", level=1); doc.add_paragraph(data["summary"])

        exp_list = data.get("experience") or []
        if exp_list:
            doc.add_heading("Experience", level=1)
            for exp in exp_list:
                pos = exp.get("position",""); co = exp.get("company","")
                sd = exp.get("start_date",""); ed = exp.get("end_date","")
                dates = f"{sd} - {ed}".strip(" -") if (sd or ed) else ""
                title = f"{pos} - {co}" if co else pos
                p = doc.add_paragraph()
                p.add_run(title).bold = True
                if dates:
                    p.add_run(f"  ({dates})").font.color.rgb = RGBColor(100, 100, 115)
                loc = (exp.get("location") or "").strip()
                if loc:
                    lp = doc.add_paragraph(); run = lp.add_run(loc)
                    run.font.size = Pt(9); run.font.color.rgb = RGBColor(100, 100, 115)
                if exp.get("description"):
                    doc.add_paragraph(exp["description"])
                for hl in exp.get("highlights") or []:
                    if hl and hl.strip():
                        doc.add_paragraph(hl.strip(), style="List Bullet")

        edu_list = data.get("education") or []
        if edu_list:
            doc.add_heading("Education", level=1)
            for ed in edu_list:
                d = ed.get("degree","")
                if ed.get("field_of_study"): d += f" in {ed['field_of_study']}"
                sd = ed.get("start_date",""); edd = ed.get("end_date","")
                dates = f"{sd} - {edd}".strip(" -") if (sd or edd) else ""
                p = doc.add_paragraph(); p.add_run(d).bold = True
                if dates:
                    p.add_run(f"  ({dates})").font.color.rgb = RGBColor(100, 100, 115)
                if ed.get("institution"):
                    ip = doc.add_paragraph(); run = ip.add_run(ed["institution"])
                    run.font.size = Pt(9); run.font.color.rgb = RGBColor(100, 100, 115)
                    if ed.get("gpa"): ip.add_run(f" · GPA {ed['gpa']}")

        sk = data.get("skills") or []
        if sk:
            doc.add_heading("Skills", level=1)
            doc.add_paragraph(", ".join(_skill_names(sk)))

        projects = data.get("projects") or []
        if projects:
            doc.add_heading("Projects", level=1)
            for proj in projects:
                pn = proj.get("name",""); pd = (proj.get("description","") or "").strip()
                pu = proj.get("url","")
                p = doc.add_paragraph(); p.add_run(pn).bold = True
                if pu: p.add_run(f"  — {pu}").font.color.rgb = RGBColor(100, 100, 115)
                if pd: doc.add_paragraph(pd)

        certs = data.get("certifications") or []
        if certs:
            doc.add_heading("Certifications", level=1)
            for c in certs:
                line = c.get("name","")
                if c.get("issuer"): line += f" — {c['issuer']}"
                if c.get("date"): line += f" ({c['date']})"
                doc.add_paragraph(line, style="List Bullet")

        langs = data.get("languages") or []
        if langs:
            doc.add_heading("Languages", level=1)
            parts = [f"{l.get('name','')} ({l.get('proficiency','')})" if l.get('proficiency') else l.get('name','') for l in langs]
            doc.add_paragraph(" | ".join(parts))

        path = OUT / f"{uuid.uuid4()}.docx"
        doc.save(str(path)); return str(path)

    async def export_json(self, data: Dict[str, Any], template_id: str = "") -> str:
        _ensure()
        path = OUT / f"{uuid.uuid4()}.json"
        path.write_text(json.dumps(data, indent=2, default=str))
        return str(path)
