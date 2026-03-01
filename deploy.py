#!/usr/bin/env python3
"""
ResumeForge — Local Premium Edition — Deploy Script
Usage: python deploy.py         (start)
       python deploy.py --stop  (stop)
       python deploy.py --reset (full clean)
"""

import os, sys, subprocess, shutil, time, json, secrets, socket, platform, argparse, traceback
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
BACKEND_DIR = SCRIPT_DIR / "backend"
FRONTEND_DIR = SCRIPT_DIR / "frontend"
VENV_DIR = BACKEND_DIR / "venv"
ENV_FILE = SCRIPT_DIR / ".env"
PID_FILE = SCRIPT_DIR / ".pids.json"

BACKEND_PORT = 8000
FRONTEND_PORT = 3000

class C:
    if platform.system() == "Windows": os.system("color")
    G = "\033[92m"; Y = "\033[93m"; R = "\033[91m"; B = "\033[1m"; D = "\033[2m"; CY = "\033[96m"; RST = "\033[0m"

def log(m): print(f"{C.G}[RF]{C.RST} {m}")
def warn(m): print(f"{C.Y}[!]{C.RST} {m}")
def err(m, ex=1): print(f"{C.R}[ERROR]{C.RST} {m}"); ex and sys.exit(ex)
def ok(m): print(f"{C.G}[✓]{C.RST} {m}")
def step(n, t, m): print(f"\n{C.CY}[{n}/{t}]{C.RST} {C.B}{m}{C.RST}")

def run(cmd, cwd=None, capture=False, check=True, timeout=300, env=None):
    e = {**os.environ, **(env or {})}
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, shell=True, capture_output=capture, text=True, env=e, check=check, timeout=timeout)

def run_bg(cmd, cwd=None, env=None, log_file=None):
    e = {**os.environ, **(env or {})}
    out = open(log_file, "w") if log_file else subprocess.DEVNULL
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if platform.system() == "Windows" else {"preexec_fn": os.setsid}
    return subprocess.Popen(cmd, cwd=str(cwd) if cwd else None, shell=True, env=e, stdout=out, stderr=subprocess.STDOUT, **kw)

def port_open(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s: return s.connect_ex(("127.0.0.1", p)) == 0

def wait_port(p, timeout=60, label=""):
    sys.stdout.write(f"  Waiting for {label or p}: "); sys.stdout.flush()
    t = time.time()
    while time.time() - t < timeout:
        if port_open(p): print(f"{C.G}ready{C.RST}"); return True
        sys.stdout.write("."); sys.stdout.flush(); time.sleep(2)
    print(f"{C.R}timeout{C.RST}"); return False

def find_exe(names):
    for n in names:
        p = shutil.which(n)
        if p: return p
    return None

def venv_py():
    if VENV_DIR.exists():
        p = VENV_DIR / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")
        if p.exists(): return str(p)
    return find_exe(["python3", "python"])

def venv_pip():
    if VENV_DIR.exists():
        p = VENV_DIR / ("Scripts/pip.exe" if platform.system() == "Windows" else "bin/pip")
        if p.exists(): return str(p)
    return find_exe(["pip3", "pip"])

def save_pids(pids):
    PID_FILE.write_text(json.dumps(pids))

def load_pids():
    return json.loads(PID_FILE.read_text()) if PID_FILE.exists() else {}

def kill_pid(pid):
    try:
        if platform.system() == "Windows":
            subprocess.run(f"taskkill /F /PID {pid} /T", shell=True, capture_output=True, check=False)
        else:
            import signal; os.killpg(os.getpgid(pid), signal.SIGTERM)
    except: pass

def load_env():
    if not ENV_FILE.exists(): return
    for line in ENV_FILE.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith("#"): continue
        if "=" in line:
            k, _, v = line.partition("="); os.environ[k.strip()] = v.strip()

def update_env(key, val):
    if not ENV_FILE.exists(): return
    lines = ENV_FILE.read_text(encoding='utf-8').splitlines()
    found = False
    for i, l in enumerate(lines):
        if l.strip().startswith(f"{key}="):
            lines[i] = f"{key}={val}"; found = True; break
    if not found: lines.append(f"{key}={val}")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding='utf-8')
    os.environ[key] = val


# ─── Step 1: Prerequisites ────────────────────────────────────
def check_prereqs():
    step(1, 6, "Checking prerequisites")
    res = {}
    py = find_exe(["python3", "python"])
    if not py: err("Python not found. Install from https://python.org")
    r = run(f'"{py}" --version', capture=True, check=False)
    ok(f"Python: {(r.stdout or r.stderr).strip()}")
    res["python"] = py

    node = find_exe(["node.exe", "node"])
    if not node: err("Node.js not found. Install from https://nodejs.org")
    r = run(f'"{node}" --version', capture=True, check=False)
    ok(f"Node.js: {r.stdout.strip()}")
    res["node"] = node

    npm = find_exe(["npm.cmd", "npm"])
    if not npm: err("npm not found")
    res["npm"] = npm
    return res


# ─── Step 2: Environment ──────────────────────────────────────
def setup_env():
    step(2, 6, "Setting up environment")
    if ENV_FILE.exists():
        log("Existing .env found")
        # Sanitize: ensure file is valid UTF-8 ASCII (fix em-dash / encoding issues)
        try:
            raw = ENV_FILE.read_bytes()
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            warn(".env has non-UTF-8 bytes, cleaning...")
            text = raw.decode('utf-8', errors='replace')
        # Strip any non-ASCII characters from comments
        clean_lines = []
        for line in text.splitlines():
            clean_lines.append(''.join(c if ord(c) < 128 else '' for c in line))
        ENV_FILE.write_text('\n'.join(clean_lines) + '\n', encoding='utf-8')
        load_env()
        if not os.environ.get("CLAUDE_API_KEY") and not os.environ.get("GEMINI_API_KEY"):
            _prompt_api_keys()
        ok(".env loaded")
        return

    env = "# ResumeForge Local Premium Edition\nDATABASE_URL=sqlite+aiosqlite:///./resumeforge.db\nCORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000\n\n# AI API Keys (at least one recommended)\nCLAUDE_API_KEY=\nGEMINI_API_KEY=\n"
    ENV_FILE.write_text(env, encoding='utf-8')
    load_env()
    _prompt_api_keys()
    ok(".env created")


def _prompt_api_keys():
    print(f"\n{C.Y}  ┌──────────────────────────────────────────────┐{C.RST}")
    print(f"{C.Y}  │  AI API Keys (optional but recommended)      │{C.RST}")
    print(f"{C.Y}  │  AI features need at least one key.           │{C.RST}")
    print(f"{C.Y}  │  You can always add them later in .env        │{C.RST}")
    print(f"{C.Y}  └──────────────────────────────────────────────┘{C.RST}\n")

    ck = input("  Claude API key (Enter to skip): ").strip()
    if ck: update_env("CLAUDE_API_KEY", ck); ok("Claude key saved")

    gk = input("  Gemini API key (Enter to skip): ").strip()
    if gk: update_env("GEMINI_API_KEY", gk); ok("Gemini key saved")

    if not ck and not gk:
        warn("No AI keys — AI features disabled. Edit .env later to add them.")


# ─── Step 3: Backend ──────────────────────────────────────────
def setup_backend(prereqs):
    step(3, 6, "Setting up backend")
    py = prereqs["python"]

    if not VENV_DIR.exists():
        log("Creating virtual environment...")
        run(f'"{py}" -m venv "{VENV_DIR}"')

    pip = venv_pip()
    pyv = venv_py()

    run(f'"{pyv}" -m pip install --upgrade pip', capture=True, check=False)
    log("Installing dependencies...")

    req = BACKEND_DIR / "requirements.txt"
    try:
        run(f'"{pip}" install -r "{req}"', cwd=BACKEND_DIR, timeout=600)
    except:
        warn("Some packages failed, trying essentials...")
        run(f'"{pip}" install fastapi uvicorn sqlalchemy aiosqlite pydantic pydantic-settings python-multipart httpx jinja2 python-slugify aiofiles email-validator python-docx pdfplumber anthropic google-generativeai fpdf2', timeout=300)

    # Copy .env to backend
    be_env = BACKEND_DIR / ".env"
    if ENV_FILE.exists():
        shutil.copy2(ENV_FILE, be_env)

    # Init DB
    log("Initializing database...")
    init = BACKEND_DIR / "_init.py"
    init.write_text('import asyncio, sys\nsys.path.insert(0,".")\nfrom app.core.database import init_db\nasyncio.run(init_db())\nprint("DB ready")')
    try:
        run(f'"{pyv}" _init.py', cwd=BACKEND_DIR, check=False)
    except: pass
    init.unlink(missing_ok=True)

    # Pre-flight
    log("Pre-flight check...")
    pf = BACKEND_DIR / "_pf.py"
    pf.write_text('import sys\nsys.path.insert(0,".")\nfrom app.main import app\nprint("OK")')
    r = run(f'"{pyv}" _pf.py', cwd=BACKEND_DIR, capture=True, check=False)
    pf.unlink(missing_ok=True)
    if r.returncode == 0:
        ok("Backend ready")
    else:
        warn(f"Pre-flight issues:\n{r.stderr or r.stdout}")


# ─── Step 4: Frontend ─────────────────────────────────────────
def setup_frontend(prereqs):
    step(4, 6, "Setting up frontend")
    npm = find_exe(["npm.cmd", "npm"])
    nm = FRONTEND_DIR / "node_modules"
    if nm.exists() and (nm / ".package-lock.json").exists():
        log("Dependencies already installed")
    else:
        log("Installing frontend dependencies...")
        run(f'"{npm}" install', cwd=FRONTEND_DIR, timeout=600)
    ok("Frontend ready")


# ─── Step 5: Start ────────────────────────────────────────────
def start_services(prereqs):
    step(5, 6, "Starting services")
    stop(quiet=True)
    load_env()

    # Copy env to backend
    be_env = BACKEND_DIR / ".env"
    if ENV_FILE.exists(): shutil.copy2(ENV_FILE, be_env)

    pids = {}
    pyv = venv_py()

    blog = SCRIPT_DIR / "backend.log"
    bp = run_bg(f'"{pyv}" -m uvicorn app.main:app --host 127.0.0.1 --port {BACKEND_PORT} --reload',
                cwd=BACKEND_DIR, log_file=blog)
    pids["backend"] = bp.pid

    npm = find_exe(["npm.cmd", "npm"])
    flog = SCRIPT_DIR / "frontend.log"
    fenv = {**os.environ, "NEXT_PUBLIC_API_URL": f"http://localhost:{BACKEND_PORT}", "PORT": str(FRONTEND_PORT)}
    fp = run_bg(f'"{npm}" run dev', cwd=FRONTEND_DIR, env=fenv, log_file=flog)
    pids["frontend"] = fp.pid

    save_pids(pids)

    bok = wait_port(BACKEND_PORT, 45, "Backend")
    fok = wait_port(FRONTEND_PORT, 60, "Frontend")

    if not bok:
        warn("Backend failed to start. Last 20 lines of backend.log:")
        if blog.exists():
            for l in blog.read_text(errors="replace").splitlines()[-20:]:
                print(f"  {C.D}{l}{C.RST}")

    return bok and fok


# ─── Step 6: Done ─────────────────────────────────────────────
def summary(ok_flag):
    step(6, 6, "Done!")
    print(f"""
{C.CY}╔═══════════════════════════════════════════════════╗
║      🚀 ResumeForge — Local Premium Edition       ║
╠═══════════════════════════════════════════════════╣
║                                                   ║
║  App:      {C.G}http://localhost:{FRONTEND_PORT}{C.CY}                ║
║  API:      {C.G}http://localhost:{BACKEND_PORT}{C.CY}                ║
║  API Docs: {C.G}http://localhost:{BACKEND_PORT}/api/docs{C.CY}       ║
║  Settings: {C.G}http://localhost:{FRONTEND_PORT}/settings{C.CY}      ║
║                                                   ║
║  AI Keys:  Edit .env or visit /settings           ║
║  Stop:     {C.Y}python deploy.py --stop{C.CY}               ║
║  Reset:    {C.Y}python deploy.py --reset{C.CY}              ║
║                                                   ║
║  ✦ All features unlocked — no account needed      ║
╚═══════════════════════════════════════════════════╝{C.RST}
""")
    if ok_flag:
        try:
            import webbrowser; webbrowser.open(f"http://localhost:{FRONTEND_PORT}")
        except: pass


# ─── Stop / Reset ─────────────────────────────────────────────
def stop(quiet=False):
    if not quiet: log("Stopping services...")
    for name, pid in load_pids().items():
        kill_pid(pid)
        if not quiet: log(f"  Stopped {name} (PID {pid})")
    for p in [BACKEND_PORT, FRONTEND_PORT]:
        if port_open(p) and platform.system() == "Windows":
            try:
                r = run(f'netstat -ano | findstr :{p}', capture=True, check=False)
                for l in (r.stdout or "").splitlines():
                    parts = l.split()
                    if parts and parts[-1].isdigit(): kill_pid(int(parts[-1]))
            except: pass
    PID_FILE.unlink(missing_ok=True)
    if not quiet: ok("Stopped")


def reset():
    stop(quiet=True)
    for f in [SCRIPT_DIR/"backend.log", SCRIPT_DIR/"frontend.log", PID_FILE, BACKEND_DIR/"resumeforge.db", BACKEND_DIR/".env"]:
        if f.exists(): f.unlink(); log(f"  Removed {f.name}")
    for d in [VENV_DIR, FRONTEND_DIR/"node_modules", FRONTEND_DIR/".next"]:
        if d.exists(): log(f"  Removing {d.name}..."); shutil.rmtree(d, ignore_errors=True)
    ok("Full reset done. Run 'python deploy.py' to redeploy.")


# ─── Main ─────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stop", action="store_true")
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()

    print(f"\n{C.CY}  🔧 ResumeForge — Local Premium Deployer{C.RST}\n")

    if args.stop: stop(); return
    if args.reset: reset(); return

    try:
        prereqs = check_prereqs()
        setup_env()
        setup_backend(prereqs)
        setup_frontend(prereqs)
        all_ok = start_services(prereqs)
        summary(all_ok)
    except KeyboardInterrupt:
        print(f"\n{C.Y}Interrupted{C.RST}"); stop(quiet=True)
    except Exception:
        traceback.print_exc()
        print(f"\n{C.Y}Try: python deploy.py --reset{C.RST}")
        sys.exit(1)


if __name__ == "__main__":
    main()
