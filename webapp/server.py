"""
server.py — Flask backend for the Waves Method Book Toolkit web UI.

Runs on http://127.0.0.1:5000. Exposes:

  GET  /                        → index.html
  GET  /static/*                → CSS/JS
  GET  /api/settings            → API key presence + default paths
  POST /api/settings            → save API key (local file, gitignored)
  GET  /api/projects            → list available projects
  POST /api/project/init        → scaffold a new project
  GET  /api/project/files       → list planning + manuscript files
  GET  /api/project/file        → read a single file
  POST /api/project/file        → write a single file
  POST /api/tasklist/create     → build Tasks.xlsx
  POST /api/tasklist/update     → update a task row
  GET  /api/tasklist/list       → list tasks
  GET  /api/tasklist/summary    → wave-level progress summary
  POST /api/scan                → run_scan.py
  POST /api/review/generate     → write the 19 checklist files
  POST /api/render/preview      → gen_preview.py
  POST /api/render/full         → gen_full_pdf.py
  POST /api/qa                  → final_qa.py
  GET  /api/download            → download a file from a project
  POST /api/llm/chat            → proxy to Claude API (non-streaming)

The server never stores book content outside the project folders.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

# Ensure Unicode on Windows consoles.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    from flask import Flask, jsonify, request, send_file, send_from_directory
except ImportError:
    print("ERROR: Flask not installed. Run: pip install flask anthropic", file=sys.stderr)
    raise SystemExit(1)


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
WEB_DIR      = Path(__file__).resolve().parent
ROOT         = WEB_DIR.parent
SCRIPTS_DIR  = ROOT / "scripts"
PROJECTS_DIR = ROOT / "projects"
CONFIG_FILE  = WEB_DIR / ".config.json"

PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

# Default Claude model — exact ID per the environment.
DEFAULT_MODEL = "claude-opus-4-7"

# Baseline system prompt enforcing the book's own anti-AI rules.
HOUSE_SYSTEM_PROMPT = (
    "You are a senior book-writing collaborator using the Waves Method. "
    "Hard rules for any prose you produce:\n"
    "- No em dashes. Use commas, parentheses, or new sentences.\n"
    "- No semicolons in body text.\n"
    "- Avoid AI-tell words: delve, leverage, robust, utilise, holistic, "
    "seamless, vibrant, unlock, unleash, tapestry, landscape, realm, journey, "
    "navigate, empower, foster, cultivate, embark, myriad, plethora, "
    "meticulous, pivotal, intricate, resonate.\n"
    "- Avoid banned phrases: \"at the end of the day\", \"in today's world\", "
    "\"let's dive in\", \"it's important to note\", \"the reality is\", "
    "\"here's the thing\".\n"
    "- Short sentences preferred. Mix with longer explanatory sentences.\n"
    "- Show through story and specific example before naming the lesson.\n"
    "- Warm, direct, first person where natural. Contractions allowed.\n"
)


# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------
app = Flask(__name__, static_folder=str(WEB_DIR / "static"), static_url_path="/static")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_config(cfg: dict) -> None:
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def get_api_key() -> str:
    return os.environ.get("ANTHROPIC_API_KEY") or load_config().get("api_key", "")


def run_script(script: str, args: list[str], cwd: Path | None = None) -> dict:
    cmd = [sys.executable, str(SCRIPTS_DIR / script)] + list(args)
    p = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr, "cmd": cmd}


def resolve_project(name: str) -> Path:
    """Resolve and validate a project path inside PROJECTS_DIR. Blocks traversal."""
    if not name or not isinstance(name, str):
        raise ValueError("missing project name")
    candidate = (PROJECTS_DIR / name).resolve()
    if PROJECTS_DIR.resolve() not in candidate.parents and candidate != PROJECTS_DIR.resolve():
        raise ValueError("project path escapes the projects root")
    return candidate


def json_error(msg: str, status: int = 400):
    return jsonify({"error": msg}), status


# ---------------------------------------------------------------------------
# Static
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory(str(WEB_DIR), "index.html")


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
@app.get("/api/settings")
def api_settings_get():
    cfg = load_config()
    key = get_api_key()
    return jsonify({
        "api_key_set": bool(key),
        "api_key_source": "env" if os.environ.get("ANTHROPIC_API_KEY") else ("file" if cfg.get("api_key") else "none"),
        "model": cfg.get("model", DEFAULT_MODEL),
        "projects_dir": str(PROJECTS_DIR),
    })


@app.post("/api/settings")
def api_settings_set():
    data = request.get_json() or {}
    cfg = load_config()
    if "api_key" in data:
        cfg["api_key"] = (data["api_key"] or "").strip()
    if "model" in data and data["model"]:
        cfg["model"] = data["model"].strip()
    save_config(cfg)
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------
@app.get("/api/projects")
def api_projects():
    items = []
    if PROJECTS_DIR.exists():
        for p in sorted(PROJECTS_DIR.iterdir()):
            if p.is_dir() and (p / "CLAUDE.md").exists():
                items.append({
                    "name": p.name,
                    "path": str(p),
                })
    return jsonify({"projects": items})


@app.post("/api/project/init")
def api_project_init():
    data = request.get_json() or {}
    name  = (data.get("name") or "").strip()
    genre = (data.get("genre") or "self-help").strip()
    if not name:
        return json_error("project name required")
    if "/" in name or "\\" in name or name.startswith("."):
        return json_error("invalid project name")
    r = run_script("init_book_project.py",
                   [name, "--path", str(PROJECTS_DIR), "--genre", genre])
    if r["rc"] != 0:
        return jsonify(r), 500
    return jsonify({**r, "project": name, "path": str(PROJECTS_DIR / name)})


@app.get("/api/project/files")
def api_project_files():
    name = request.args.get("project", "")
    try:
        root = resolve_project(name)
    except ValueError as e:
        return json_error(str(e))
    if not root.exists():
        return json_error("project not found", 404)

    def listing(folder: Path) -> list[dict]:
        out = []
        for p in sorted(folder.glob("*")):
            if p.is_file() and p.suffix.lower() in (".md", ".txt", ".json"):
                out.append({
                    "name": p.name,
                    "rel":  str(p.relative_to(root)).replace("\\", "/"),
                    "size": p.stat().st_size,
                })
        return out

    return jsonify({
        "planning":   listing(root / "00-planning"),
        "manuscript": listing(root / "01-manuscript"),
        "root":       listing(root),
        "reviews":    listing(root / "00-planning" / "Review Checklists"),
    })


@app.get("/api/project/file")
def api_project_file_get():
    name = request.args.get("project", "")
    rel  = (request.args.get("rel") or "").replace("\\", "/")
    try:
        root = resolve_project(name)
    except ValueError as e:
        return json_error(str(e))
    if ".." in rel.split("/"):
        return json_error("invalid path")
    target = (root / rel).resolve()
    if root not in target.parents:
        return json_error("path escapes project")
    if not target.exists():
        return json_error("file not found", 404)
    return jsonify({"content": target.read_text(encoding="utf-8", errors="replace")})


@app.post("/api/project/file")
def api_project_file_set():
    data = request.get_json() or {}
    name = data.get("project", "")
    rel  = (data.get("rel") or "").replace("\\", "/")
    content = data.get("content", "")
    try:
        root = resolve_project(name)
    except ValueError as e:
        return json_error(str(e))
    if ".." in rel.split("/"):
        return json_error("invalid path")
    target = (root / rel).resolve()
    if root not in target.parents:
        return json_error("path escapes project")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return jsonify({"ok": True, "bytes": len(content.encode("utf-8"))})


# ---------------------------------------------------------------------------
# Task tracker
# ---------------------------------------------------------------------------
def _tasks_path(project: str) -> Path:
    root = resolve_project(project)
    return root / f"{project}_Tasks.xlsx"


@app.post("/api/tasklist/create")
def api_tasklist_create():
    data = request.get_json() or {}
    project = data.get("project", "")
    try:
        out = _tasks_path(project)
    except ValueError as e:
        return json_error(str(e))
    out.parent.mkdir(parents=True, exist_ok=True)
    r = run_script("create_tasklist.py", [project, "--out", str(out)])
    return jsonify({**r, "file": str(out)})


@app.get("/api/tasklist/list")
def api_tasklist_list():
    project = request.args.get("project", "")
    try:
        p = _tasks_path(project)
    except ValueError as e:
        return json_error(str(e))
    if not p.exists():
        return json_error("tasks file missing", 404)
    try:
        from openpyxl import load_workbook
    except ImportError:
        return json_error("openpyxl not installed", 500)
    wb = load_workbook(p)
    if "Tasks" not in wb.sheetnames:
        return json_error("no Tasks sheet", 500)
    ws = wb["Tasks"]
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rows.append({
            "num": row[0], "phase": row[1], "wave": row[2], "task": row[3],
            "details": row[4], "status": row[5], "date": row[6], "notes": row[7],
        })
    return jsonify({"rows": rows, "file": str(p)})


@app.post("/api/tasklist/update")
def api_tasklist_update():
    data = request.get_json() or {}
    project = data.get("project", "")
    try:
        p = _tasks_path(project)
    except ValueError as e:
        return json_error(str(e))
    if not p.exists():
        return json_error("tasks file missing", 404)
    args = [str(p), "--task", str(data.get("task", 0))]
    if data.get("status"):
        args += ["--status", data["status"]]
    if data.get("notes") is not None:
        args += ["--notes", data["notes"]]
    if data.get("no_date"):
        args += ["--no-date"]
    elif data.get("date"):
        args += ["--date", data["date"]]
    r = run_script("update_tasklist.py", args)
    return jsonify(r)


@app.get("/api/tasklist/summary")
def api_tasklist_summary():
    project = request.args.get("project", "")
    try:
        p = _tasks_path(project)
    except ValueError as e:
        return json_error(str(e))
    if not p.exists():
        return json_error("tasks file missing", 404)
    r = run_script("update_tasklist.py", [str(p), "--summary"])
    return jsonify(r)


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------
@app.post("/api/scan")
def api_scan():
    data = request.get_json() or {}
    project = data.get("project", "")
    try:
        root = resolve_project(project)
    except ValueError as e:
        return json_error(str(e))
    ms = root / "01-manuscript"
    if not ms.exists():
        return json_error("manuscript folder missing", 404)
    r = run_script("run_scan.py", ["--manuscript", str(ms), "--json"])
    parsed = None
    try:
        parsed = json.loads(r["stdout"]) if r["stdout"].strip() else None
    except Exception:
        parsed = None
    return jsonify({**r, "data": parsed})


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------
@app.post("/api/review/generate")
def api_review_generate():
    data = request.get_json() or {}
    project = data.get("project", "")
    try:
        root = resolve_project(project)
    except ValueError as e:
        return json_error(str(e))
    dest = root / "00-planning" / "Review Checklists"
    source = ROOT / "Review Checklists"
    args = [project, "--dest", str(dest), "--overwrite"]
    if source.exists():
        args += ["--source", str(source)]
    r = run_script("create_review_checklist.py", args)
    return jsonify({**r, "dest": str(dest)})


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------
@app.post("/api/render/preview")
def api_render_preview():
    data = request.get_json() or {}
    project   = data.get("project", "")
    author    = data.get("author", "") or "Author"
    chapters  = str(data.get("chapters", 3))
    try:
        root = resolve_project(project)
    except ValueError as e:
        return json_error(str(e))
    out = root / f"{project}_Preview.pdf"
    args = ["--project", project, "--author", author,
            "--manuscript", str(root / "01-manuscript"),
            "--fonts", str(ROOT / "fonts" / "static"),
            "--chapters", chapters,
            "--out", str(out)]
    r = run_script("gen_preview.py", args)
    return jsonify({**r, "file": str(out)})


@app.post("/api/render/full")
def api_render_full():
    data = request.get_json() or {}
    project  = data.get("project", "")
    author   = data.get("author", "") or "Author"
    subtitle = data.get("subtitle", "")
    try:
        root = resolve_project(project)
    except ValueError as e:
        return json_error(str(e))
    out = root / f"{project}_Final.pdf"
    args = ["--project", project, "--author", author,
            "--subtitle", subtitle,
            "--manuscript", str(root / "01-manuscript"),
            "--fonts", str(ROOT / "fonts" / "static"),
            "--out", str(out)]
    r = run_script("gen_full_pdf.py", args)
    return jsonify({**r, "file": str(out)})


# ---------------------------------------------------------------------------
# Final QA
# ---------------------------------------------------------------------------
@app.post("/api/qa")
def api_qa():
    data = request.get_json() or {}
    project = data.get("project", "")
    kind    = data.get("kind", "full")  # "full" or "preview"
    try:
        root = resolve_project(project)
    except ValueError as e:
        return json_error(str(e))
    pdf = root / (f"{project}_Final.pdf" if kind == "full" else f"{project}_Preview.pdf")
    if not pdf.exists():
        return json_error("PDF not found. Render it first.", 404)
    r = run_script("final_qa.py", [str(pdf), "--json"])
    parsed = None
    try:
        parsed = json.loads(r["stdout"]) if r["stdout"].strip() else None
    except Exception:
        parsed = None
    return jsonify({**r, "data": parsed, "file": str(pdf)})


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------
@app.get("/api/download")
def api_download():
    name = request.args.get("project", "")
    rel  = (request.args.get("rel") or "").replace("\\", "/")
    try:
        root = resolve_project(name)
    except ValueError as e:
        return json_error(str(e))
    if ".." in rel.split("/"):
        return json_error("invalid path")
    target = (root / rel).resolve()
    if root not in target.parents:
        return json_error("path escapes project")
    if not target.exists():
        return json_error("file not found", 404)
    return send_file(str(target), as_attachment=True)


# ---------------------------------------------------------------------------
# LLM proxy
# ---------------------------------------------------------------------------
@app.post("/api/llm/chat")
def api_llm_chat():
    try:
        from anthropic import Anthropic
    except ImportError:
        return json_error("anthropic SDK not installed. Run: pip install anthropic", 500)

    key = get_api_key()
    if not key:
        return json_error("ANTHROPIC_API_KEY not set. Set it on the Settings sheet.", 400)

    data = request.get_json() or {}
    cfg = load_config()
    model = data.get("model") or cfg.get("model") or DEFAULT_MODEL
    max_tokens = int(data.get("max_tokens", 4096))
    system = data.get("system", "") or HOUSE_SYSTEM_PROMPT
    if data.get("extend_system"):
        system = HOUSE_SYSTEM_PROMPT + "\n\n" + data["extend_system"]
    messages = data.get("messages", [])
    if not messages:
        return json_error("messages required")

    try:
        client = Anthropic(api_key=key)
        resp = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        text = "".join(
            getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text"
        )
        return jsonify({
            "content": text,
            "stop_reason": resp.stop_reason,
            "usage": {
                "input_tokens": getattr(resp.usage, "input_tokens", None),
                "output_tokens": getattr(resp.usage, "output_tokens", None),
            },
            "model": model,
        })
    except Exception as exc:
        return json_error(f"LLM call failed: {exc}", 500)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Waves Method web UI.")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5000)
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()
    print(f"Starting Waves Method web UI on http://{args.host}:{args.port}")
    print(f"Projects directory: {PROJECTS_DIR}")
    app.run(host=args.host, port=args.port, debug=args.debug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
