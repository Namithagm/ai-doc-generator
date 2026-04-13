"""
main.py — FastAPI application entry point.
Provides endpoints for project scanning, doc generation, and file downloads.
"""

import os
import shutil
import zipfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from app.services.parser import scan_project
from app.services.ai_engine import generate_full_documentation
from app.services.analyzer import build_analytics
from app.services.markdown_generator import save_readme, save_docs_md, save_json_doc

load_dotenv()

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="AI Auto Documentation Generator",
    description="Scans code projects and generates complete developer documentation via Groq AI.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request / Response Models ───────────────────────────────────────────────

class ScanRequest(BaseModel):
    folder_path: str


class GenerateRequest(BaseModel):
    folder_path: str  # local path OR extracted upload path


# ─── Endpoints ───────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "ok", "service": "AI Auto Documentation Generator"}


@app.post("/upload-zip")
async def upload_zip(file: UploadFile = File(...)):
    """
    Upload a ZIP archive of a project. Extracts it and returns the
    extracted folder path for use in /scan-project and /generate-docs.
    """
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are accepted.")

    dest_zip = UPLOAD_DIR / file.filename
    extract_dir = UPLOAD_DIR / Path(file.filename).stem

    # Save uploaded zip
    with dest_zip.open("wb") as f:
        content = await file.read()
        f.write(content)

    # Extract
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    with zipfile.ZipFile(dest_zip, "r") as z:
        z.extractall(extract_dir)

    return {"extracted_path": str(extract_dir), "filename": file.filename}


@app.post("/scan-project")
def scan_project_endpoint(req: ScanRequest):
    """
    Scan a local project folder. Returns file tree, stats, detected routes,
    imports, and a sample of code — without making any AI calls.
    """
    folder = Path(req.folder_path)
    if not folder.exists() or not folder.is_dir():
        raise HTTPException(status_code=404, detail=f"Folder not found: {req.folder_path}")

    try:
        scan = scan_project(str(folder))
        analytics = build_analytics(scan)
        return {
            "tree_string": scan["tree_string"],
            "stats": scan["stats"],
            "analytics": analytics,
            "routes_preview": scan["all_routes"][:10],
            "imports_preview": scan["all_imports"][:20],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-docs")
def generate_docs_endpoint(req: GenerateRequest):
    """
    Full pipeline: scan → AI documentation generation → markdown export.
    Returns the complete documentation JSON and output file paths.
    """
    folder = Path(req.folder_path)
    if not folder.exists() or not folder.is_dir():
        raise HTTPException(status_code=404, detail=f"Folder not found: {req.folder_path}")

    try:
        # 1. Scan
        scan = scan_project(str(folder))
        analytics = build_analytics(scan)

        # 2. Generate docs via AI
        doc = generate_full_documentation(scan)

        # 3. Save outputs
        readme_path = save_readme(doc, str(OUTPUT_DIR))
        docs_path = save_docs_md(doc, analytics, str(OUTPUT_DIR))
        json_path = save_json_doc(doc, str(OUTPUT_DIR))

        return {
            **doc,
            "analytics": analytics,
            "output_files": {
                "readme": readme_path,
                "docs": docs_path,
                "json": json_path,
            },
        }
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download-readme")
def download_readme():
    """Download the most recently generated README.md."""
    path = OUTPUT_DIR / "README.md"
    if not path.exists():
        raise HTTPException(status_code=404, detail="README.md not yet generated. Run /generate-docs first.")
    return FileResponse(path, media_type="text/markdown", filename="README.md")


@app.get("/download-docs")
def download_docs():
    """Download the most recently generated docs.md."""
    path = OUTPUT_DIR / "docs.md"
    if not path.exists():
        raise HTTPException(status_code=404, detail="docs.md not yet generated. Run /generate-docs first.")
    return FileResponse(path, media_type="text/markdown", filename="docs.md")
