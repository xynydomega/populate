import asyncio
import shutil
import threading
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

import chats
import cleanup
import db
import harness
import parsers
import audio_jobs
import tts
import stack_engine
import reconstruction_engine
import formalisation_engine

BASE_DIR = Path(__file__).parent
BOOKS_DIR = BASE_DIR / "books"
STATIC_DIR = BASE_DIR / "static"

ALLOWED_EXT = {".epub", ".pdf", ".docx", ".txt", ".md", ".markdown", ".html", ".htm"}
MAX_UPLOAD_MB = 200
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    BOOKS_DIR.mkdir(exist_ok=True)
    db.init_db()
    db.migrate_legacy(BOOKS_DIR)
    try:
        tts.ensure_voices()
    except Exception as e:
        print(f"Voice download failed: {e}")
    yield


app = FastAPI(title="Book Reader", lifespan=lifespan)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    voice: str
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


class ProgressRequest(BaseModel):
    chapter: int = Field(ge=0)
    sentence: int = Field(ge=0)


def _load_book(book_id: str) -> dict:
    book = db.load_book(book_id)
    if book is None:
        raise HTTPException(404, "Book not found")
    return book


def _save_book(book: dict) -> None:
    db.save_book(book)


def _load_progress(book_id: str) -> dict | None:
    return db.get_progress(book_id)


def _summary(book: dict) -> dict:
    out = {
        "id": book["id"],
        "title": book["title"],
        "format": book["format"],
        "uploaded": book["uploaded"],
        "pages": book.get("pages"),
        "progress": _load_progress(book["id"]),
        "chapters": [
            {
                "index": i,
                "title": ch["title"],
                "chars": len(ch["text"]),
                "sentences": len(ch.get("sentences") or []),
                "page_start": ch.get("page_start"),
                "page_end": ch.get("page_end"),
                "level": ch.get("level"),
                "section": ch.get("section"),
            }
            for i, ch in enumerate(book["chapters"])
        ],
    }
    if book.get("warning"):
        out["warning"] = book["warning"]
    return out


def _split_chapter_sentences(ch: dict) -> tuple[list[str], list[int] | None]:
    segments = ch.get("segments")
    if segments:
        sents: list[str] = []
        pages: list[int] = []
        for seg in segments:
            for s in tts.split_sentences(seg["text"]):
                sents.append(s)
                pages.append(seg["page"])
        return sents, pages
    return tts.split_sentences(ch["text"]), None


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/map")
async def mental_map():
    return FileResponse(STATIC_DIR / "map.html")


@app.get("/api/status")
async def status():
    voices = await run_in_threadpool(tts.list_voices)
    llm = await run_in_threadpool(cleanup.available)
    return {"voices": voices, "llm": llm, "llm_model": cleanup.model_id() if llm else None}


_PARSE_STATUS: dict[str, dict] = {}


def _set_status(book_id: str, **kw) -> dict:
    st = _PARSE_STATUS.setdefault(
        book_id, {"status": "parsing", "page": 0, "total": 0, "updated": time.time()}
    )
    st.update(kw)
    st["updated"] = time.time()
    return st


def _prune_status() -> None:
    now = time.time()
    for bid in [
        b
        for b, st in _PARSE_STATUS.items()
        if st.get("status") in ("ready", "error") and now - st.get("updated", 0) > 3600
    ]:
        _PARSE_STATUS.pop(bid, None)


_ENHANCE_STATUS: dict[str, dict] = {}


def _prune_enhance() -> None:
    while len(_ENHANCE_STATUS) > 20:
        stale = next(
            (k for k, st in _ENHANCE_STATUS.items() if st.get("state") != "running"),
            None,
        )
        if stale is None:
            break
        _ENHANCE_STATUS.pop(stale, None)


async def _parse_background(book_id: str, dest: Path, ext: str, name: str) -> None:
    bdir = BOOKS_DIR / book_id
    try:
        def on_progress(done: int, total: int) -> None:
            st = _PARSE_STATUS.get(book_id)
            if st is not None:
                st["page"] = done
                st["total"] = total

        chapters, meta = await run_in_threadpool(
            parsers.parse_book, dest, progress=on_progress
        )
        for ch in chapters:
            ch["sentences"], ch["sentence_pages"] = _split_chapter_sentences(ch)
            ch.pop("segments", None)
        title = meta.get("title") or Path(name).stem
        book = {
            "id": book_id,
            "title": title,
            "format": ext.lstrip("."),
            "uploaded": time.time(),
            "pages": meta.get("pages"),
            "chapters": chapters,
        }
        if meta.get("warning"):
            book["warning"] = meta["warning"]
        _save_book(book)
        _set_status(
            book_id,
            status="ready",
            page=meta.get("pages") or 0,
            warning=meta.get("warning"),
        )
    except Exception as e:
        db.delete_book(book_id)
        shutil.rmtree(bdir, ignore_errors=True)
        _set_status(book_id, status="error", error=str(e) or "Parse failed")


@app.post("/api/books")
async def upload_book(file: UploadFile):
    name = file.filename or "book"
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"Unsupported format {ext or '(none)'}. Use EPUB, PDF, DOCX, TXT, MD, or HTML.")
    # read in chunks so an oversize file never lands fully in RAM or on disk
    buf = bytearray()
    while chunk := await file.read(1024 * 1024):
        buf.extend(chunk)
        if len(buf) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, f"File too large (limit {MAX_UPLOAD_MB} MB).")
    content = bytes(buf)
    if not content:
        raise HTTPException(400, "Empty file")
    book_id = uuid.uuid4().hex[:12]
    bdir = BOOKS_DIR / book_id
    bdir.mkdir()
    dest = bdir / f"original{ext}"
    dest.write_bytes(content)
    total = 0
    if ext == ".pdf":
        try:
            import fitz

            with fitz.open(str(dest)) as d:
                total = d.page_count
        except Exception:
            total = 0
    _prune_status()
    _set_status(book_id, status="parsing", page=0, total=total)
    asyncio.create_task(_parse_background(book_id, dest, ext, name))
    return {"id": book_id, "status": "parsing", "pages": total or None}


@app.get("/api/books/{book_id}/status")
async def book_status(book_id: str):
    st = _PARSE_STATUS.get(book_id)
    if st:
        return {k: st.get(k) for k in ("status", "page", "total", "error", "warning")}
    if db.book_exists(book_id):
        return {"status": "ready"}
    raise HTTPException(404, "Book not found")


@app.get("/api/books")
async def list_books():
    return [_summary(book) for book in db.all_books()]


@app.get("/api/books/{book_id}")
async def get_book(book_id: str):
    return _summary(_load_book(book_id))


@app.delete("/api/books/{book_id}")
async def delete_book(book_id: str):
    if not db.book_exists(book_id):
        raise HTTPException(404, "Book not found")
    db.delete_book(book_id)  # cascades progress + marks
    bdir = BOOKS_DIR / book_id
    if bdir.is_dir():
        shutil.rmtree(bdir, ignore_errors=True)
    _PARSE_STATUS.pop(book_id, None)
    return {"ok": True}


@app.put("/api/books/{book_id}/progress")
async def save_progress(book_id: str, req: ProgressRequest):
    book = _load_book(book_id)
    chapters = book["chapters"]
    if req.chapter >= len(chapters):
        raise HTTPException(400, "Chapter out of range")
    sents = len(chapters[req.chapter].get("sentences") or [])
    sentence = min(req.sentence, max(sents - 1, 0))
    data = {"chapter": req.chapter, "sentence": sentence, "updated": time.time()}
    db.set_progress(book_id, req.chapter, sentence, data["updated"])
    return {"ok": True, "progress": data}


@app.get("/api/books/{book_id}/chapters/{index}")
async def get_chapter(book_id: str, index: int):
    book = _load_book(book_id)
    if index < 0 or index >= len(book["chapters"]):
        raise HTTPException(404, "Chapter not found")
    ch = book["chapters"][index]
    return {
        "title": ch["title"],
        "sentences": ch["sentences"],
        "text": ch["text"],
        "blocks": ch.get("blocks") or [],
        "page_start": ch.get("page_start"),
        "page_end": ch.get("page_end"),
        "sentence_pages": ch.get("sentence_pages"),
    }


def _html_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@app.get("/api/books/{book_id}/search")
async def search_in_book(book_id: str, q: str, limit: int = 50):
    """Case-insensitive sentence-level search within one book (B3)."""
    if not q or len(q.strip()) < 2:
        raise HTTPException(400, "Query must be at least 2 characters")
    book = _load_book(book_id)
    needle = q.strip().lower()
    matches = []
    total = 0
    for ci, ch in enumerate(book.get("chapters", [])):
        sentences = ch.get("sentences") or []
        pages = ch.get("sentence_pages") or []
        for si, sent in enumerate(sentences):
            pos = sent.lower().find(needle)
            if pos < 0:
                continue
            total += 1
            if len(matches) >= limit:
                continue
            start = max(0, pos - 60)
            end = min(len(sent), pos + len(needle) + 60)
            prefix = _html_escape(sent[start:pos])
            hit = _html_escape(sent[pos:pos + len(needle)])
            suffix = _html_escape(sent[pos + len(needle):end])
            ellipsis_l = "…" if start > 0 else ""
            ellipsis_r = "…" if end < len(sent) else ""
            snippet = f"{ellipsis_l}{prefix}<mark>{hit}</mark>{suffix}{ellipsis_r}"
            page = pages[si] if si < len(pages) else ch.get("page_start")
            matches.append({
                "chapter": ci,
                "sentence": si,
                "title": ch.get("title") or "",
                "snippet": snippet,
                "page": page,
            })
    return {"query": q.strip(), "total": total, "matches": matches}


@app.get("/api/books/{book_id}/marks")
async def get_marks(book_id: str):
    """List bookmarks + highlights for a book (B11)."""
    if not db.book_exists(book_id):
        raise HTTPException(404, "Book not found")
    marks = db.list_marks(book_id)
    return {
        "bookmarks": [m for m in marks if m["kind"] == "bookmark"],
        "highlights": [m for m in marks if m["kind"] == "highlight"],
    }


class MarkRequest(BaseModel):
    chapter: int = Field(ge=0)
    sentence: int = Field(ge=0)
    kind: str = Field(pattern="^(bookmark|highlight)$")


@app.post("/api/books/{book_id}/marks")
async def create_mark(book_id: str, req: MarkRequest):
    """Create a bookmark/highlight; same position dedupes (B11)."""
    book = _load_book(book_id)
    if req.chapter >= len(book["chapters"]):
        raise HTTPException(400, "Chapter out of range")
    sents = len(book["chapters"][req.chapter].get("sentences") or [])
    if req.sentence >= max(sents, 1):
        raise HTTPException(400, "Sentence out of range")
    mark = db.add_mark(book_id, req.chapter, req.sentence, req.kind)
    return {"ok": True, "mark": mark}


@app.delete("/api/books/{book_id}/marks/{mark_id}")
async def remove_mark(book_id: str, mark_id: int):
    if not db.book_exists(book_id):
        raise HTTPException(404, "Book not found")
    if not db.delete_mark(book_id, mark_id):
        raise HTTPException(404, "Mark not found")
    return {"ok": True}


@app.put("/api/settings")
async def save_settings(req: dict):
    """Save user preferences: {theme, fontFamily, fontSize, speed, voice}"""
    db.put_settings(req)
    return {"ok": True}


@app.get("/api/settings")
async def load_settings():
    """Load user preferences, fall back to defaults"""
    stored = db.get_settings()
    if stored is not None:
        return stored
    return {
        "theme": "dark",
        "fontFamily": "system-ui, -apple-system, 'Segoe UI', sans-serif",
        "fontSize": "16px",
        "speed": 1.0,
        "voice": "",
    }


def _run_enhance(book_id: str, index: int) -> None:
    key = f"{book_id}:{index}"
    try:
        book = _load_book(book_id)
        ch = book["chapters"][index]
        original = ch["original_text"]
        chunks = cleanup.split_chunks(original)
        total = len(chunks)
        cleaned_parts: list[str] = []
        for i, chunk in enumerate(chunks):
            job = _ENHANCE_STATUS.get(key)
            if job is None or job.get("state") != "running":
                return
            piece = cleanup.enhance_chunk(chunk)
            cleaned_parts.append(piece)
            ch["text"] = "\n\n".join(cleaned_parts + chunks[i + 1:])
            ch["sentences"] = tts.split_sentences(ch["text"])
            ch.pop("sentence_pages", None)
            _save_book(book)
            job = _ENHANCE_STATUS.get(key)
            if job is None or job.get("state") != "running":
                return
            job["chunk"] = i + 1
            job["sentences"] = ch["sentences"]
        ch["text"] = "\n\n".join(cleaned_parts)
        ch["sentences"] = tts.split_sentences(ch["text"])
        ch.pop("sentence_pages", None)
        _save_book(book)
        job = _ENHANCE_STATUS.get(key)
        if job is None or job.get("state") != "running":
            return
        job.update({"state": "done", "chunk": total, "sentences": ch["sentences"]})
    except Exception as e:
        job = _ENHANCE_STATUS.get(key)
        if job is not None:
            job.update({"state": "error", "error": str(e) or "AI cleanup failed"})


@app.post("/api/books/{book_id}/chapters/{index}/enhance", status_code=202)
async def enhance_chapter(book_id: str, index: int):
    book = _load_book(book_id)
    if index < 0 or index >= len(book["chapters"]):
        raise HTTPException(404, "Chapter not found")
    if not cleanup.available():
        raise HTTPException(503, "Groq AI is not available (missing GROQ_API_KEY)")
    key = f"{book_id}:{index}"
    job = _ENHANCE_STATUS.get(key)
    if job is not None and job.get("state") == "running":
        raise HTTPException(409, "Enhance already running")
    ch = book["chapters"][index]
    ch.setdefault("original_text", ch["text"])
    _save_book(book)
    total = len(cleanup.split_chunks(ch["original_text"]))
    _prune_enhance()
    _ENHANCE_STATUS[key] = {
        "state": "running",
        "chunk": 0,
        "total": total,
        "sentences": None,
        "error": None,
    }
    threading.Thread(target=_run_enhance, args=(book_id, index), daemon=True).start()
    return {"state": "running", "chunk": 0, "total": total}


@app.get("/api/books/{book_id}/chapters/{index}/enhance/status")
async def enhance_status(book_id: str, index: int):
    job = _ENHANCE_STATUS.get(f"{book_id}:{index}")
    if job is None:
        raise HTTPException(404, "No enhance job for this chapter")
    return {k: job.get(k) for k in ("state", "chunk", "total", "sentences", "error")}


@app.post("/api/tts")
async def synthesize(req: TTSRequest):
    try:
        wav = await run_in_threadpool(
            tts.synthesize, req.text, req.voice, 1.0 / req.speed
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    return Response(content=wav, media_type="audio/wav")


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


@app.post("/api/map/chat")
async def map_chat(req: ChatRequest):
    message = req.message
    if not message.strip():
        raise HTTPException(400, "Say something first")
    if not cleanup.available():
        raise HTTPException(503, "Groq AI is not available (missing GROQ_API_KEY)")
    try:
        chat_id = chats.chat_id_for(req.session_id or "map-session")
        chat = chats.load(chat_id)
        result = await run_in_threadpool(
            harness.answer,
            message,
            session_id=req.session_id or "map-session",
            context=chats.context(chat, message) if chat else None,
        )
    except Exception as e:
        raise HTTPException(502, f"AI chat failed: {e}")
    chats.save_turn(chat_id, message, result.reply, title="Map chat", source="map")
    return {
        "reply": result.reply,
        "notes_used": [n["name"] for n in result.notes_used],
        "unknown": result.unknown,
        "process_steps": [
            {"step": s.step, "name": s.name, "status": s.status, "detail": s.detail}
            for s in result.process_steps
        ],
    }


class ChatNodeRequest(BaseModel):
    message: str
    node_id: str
    context: dict | None = None


@app.post("/api/map/chat-node")
async def map_chat_node(req: ChatNodeRequest):
    """AI21 reconstruction + AI22 formalisation for a selected map node.

    Builds the AI20 stack for the node's concept, reconstructs a candidate
    via AI21, then validates via AI22 (structural, anchor, consistency,
    bounded retry, memory commit, delivery).
    """
    if not cleanup.available():
        raise HTTPException(503, "Groq AI is not available (missing GROQ_API_KEY)")

    # Build stack for the node's concept path
    concept_path = req.context.get("concept_path") if req.context else None
    subject = concept_path[0] if concept_path and len(concept_path) > 0 else None
    concept = concept_path[1] if concept_path and len(concept_path) > 1 else None

    try:
        stack = await run_in_threadpool(
            stack_engine.build_stack, None, subject, concept
        )
    except Exception as e:
        raise HTTPException(502, f"Stack build failed: {e}")

    # Generator wrapper: cleanup.converse takes [{"role","content"}] list
    def generator(prompt: str) -> str:
        return cleanup.converse([{"role": "user", "content": prompt}])

    # Repairer wrapper: ask the model to fix issues using permitted evidence
    def repairer(original_candidate: str, issues: list, permitted_evidence: dict) -> str:
        fix_prompt = (
            "Fix the following candidate based on these issues:\n"
            + "\n".join("- " + str(i) for i in issues)
            + "\n\nPermitted evidence:\n"
            + str(permitted_evidence)
            + "\n\nOriginal candidate: " + original_candidate
            + "\n\nReturn only the corrected candidate text."
        )
        return cleanup.converse([{"role": "user", "content": fix_prompt}])

    # Memory adapter: simple commit that always succeeds
    def memory_adapter(contribution: dict, stack_dict: dict) -> dict:
        return {"committed": True, "reason": "COMMITTED"}

    # Contribution from the selected node
    contribution = {
        "concept_path": concept_path or [],
        "definition": (req.context.get("definition") or ""),
        "purpose": (req.context.get("purpose") or ""),
        "anchors": (req.context.get("anchors") or []),
    }

    try:
        result = await run_in_threadpool(
            formalisation_engine.formalise,
            {
                "intent": {
                    "intent": "definition",
                    "subject": subject,
                    "concept": concept,
                    "reference": None,
                    "confidence": 0.9,
                },
                "knowledge": {
                    "intent": "definition",
                    "selected_entries": [e for e in (stack.get("entries") or []) if e.get("note_path") == req.node_id],
                    "definitions": [],
                    "has_knowledge": bool(stack.get("entries")),
                    "anchors": [],
                },
                "ordered": {
                    "intent": "definition",
                    "ordered_items": [],
                    "contradiction_notes": [],
                    "total_items": 0,
                },
                "candidate": {
                    "intent": "definition",
                    "prompt": req.message,
                    "candidate": "",
                    "source_verified": False,
                },
                "continuity": {
                    "reference_resolved": False,
                    "reference": None,
                    "subject_continuity": False,
                    "miniLM_used": False,
                    "excluded": [],
                },
            },
            stack=stack,
            context=req.context,
            generator=generator,
            repairer=repairer,
            memory_adapter=memory_adapter,
            contribution=contribution,
            max_retries=2,
        )
    except Exception as e:
        raise HTTPException(502, f"AI formalisation failed: {e}")

    return {
        "status": result["status"],
        "reply": result.get("response"),
        "attempts": result.get("attempts", 1),
        "validation": result.get("validation", {}),
        "memory_commit": result.get("memory_commit", {}),
        "issues": result.get("issues", []),
        "pipeline": result.get("pipeline", {}),
    }


class StackQuery(BaseModel):
    subject: str | None = None
    concept: str | None = None


@app.get("/api/map/stack")
async def map_stack(subject: str | None = None, concept: str | None = None):
    """Serve AI20 stack entries grouped by zoom level for the mental map.

    Levels:
      Z1 (topics): path length 1 — subject-level entries
      Z2 (concepts): path length 2 — subject/concept entries
      Z3 (aspects): path length 3+ — aspect child notes (is_aspect)
      Z4 (details): attributes, behaviours, purposes from all entries
    """
    try:
        stack = await run_in_threadpool(
            stack_engine.build_stack, None, subject, concept
        )
    except Exception as e:
        raise HTTPException(502, f"Stack build failed: {e}")

    entries = stack.get("entries") or []
    levels = {1: [], 2: [], 3: [], 4: []}

    for e in entries:
        path = e.get("concept_path") or []
        depth = len(path)

        level_entry = {
            "id": e.get("note_path") or "/".join(path),
            "label": (path[-1] if path else "Root"),
            "type": "aspect" if e.get("is_aspect") else (
                "topic" if depth <= 1 else "concept"),
            "level": min(depth, 4),
            "concept_path": path,
            "definition": e.get("definition", ""),
            "purpose": e.get("purpose", ""),
            "anchors": e.get("anchors") or [],
            "verified": e.get("verified", False),
            "behaviours": e.get("behaviours") or [],
            "attributes": e.get("attributes") or [],
        }

        if depth <= 1:
            levels[1].append(level_entry)
        elif depth == 2:
            levels[2].append(level_entry)
        elif depth == 3:
            levels[3].append(level_entry)
        else:
            levels[4].append(level_entry)

        # Level 4: detail nodes from attributes, behaviours, purposes
        if e.get("definition"):
            levels[4].append({
                "id": level_entry["id"] + "::definition",
                "label": "Definition: " + e["definition"][:60],
                "type": "detail",
                "level": 4,
                "concept_path": path,
                "kind": "definition",
                "text": e["definition"],
            })
        if e.get("purpose"):
            levels[4].append({
                "id": level_entry["id"] + "::purpose",
                "label": "Purpose: " + e["purpose"][:60],
                "type": "detail",
                "level": 4,
                "concept_path": path,
                "kind": "purpose",
                "text": e["purpose"],
            })
        for b in (e.get("behaviours") or []):
            levels[4].append({
                "id": level_entry["id"] + "::behaviour::" + str(hash(b)),
                "label": "Behaviour: " + b[:60],
                "type": "detail",
                "level": 4,
                "concept_path": path,
                "kind": "behaviour",
                "text": b,
            })
        for attr in (e.get("attributes") or []):
            levels[4].append({
                "id": level_entry["id"] + "::attribute::" + str(attr.get("name", "")),
                "label": "Attribute: " + str(attr.get("name", "")),
                "type": "detail",
                "level": 4,
                "concept_path": path,
                "kind": "attribute",
                "text": str(attr.get("name", "")),
                "behaviours": attr.get("behaviours") or [],
            })

    return {
        "stack_id": stack.get("stack_id"),
        "built_at": stack.get("built_at"),
        "levels": levels,
        "counts": {k: len(v) for k, v in levels.items()},
    }


class MapGenerateRequest(BaseModel):
    topic: str
    source_text: str


@app.post("/api/map/generate")
async def map_generate(req: MapGenerateRequest):
    """AI-generated mental map from topic + source material.

    Runs the six learning processes:
      1 Identify     - extract the core concept from topic + source
      2 Componentialise - break source into attributes, behaviours, purposes, aspects
      3 Anchor       - link to existing familiar concepts (if any in stack)
      4 Stack        - assemble into AI20 stack structure
      5 Reconstruct  - AI21 build coherent reconstruction
      6 Formalise    - AI22 validate before delivery

    Returns map nodes grouped by level (1=topic, 2=concept, 3=aspect, 4=detail).
    """
    if not cleanup.available():
        raise HTTPException(503, "Groq AI is not available (missing GROQ_API_KEY)")

    topic = req.topic.strip()
    source_text = req.source_text.strip()
    if not topic or not source_text:
        raise HTTPException(400, "Both topic and source_text are required")

    # Step 1-2: Ask Groq to break down source into map components
    breakdown_prompt = (
        "You are building a mental map from source material. "
        "Topic: " + topic + "\n\n"
        "Source text:\n" + source_text + "\n\n"
        "Break this down into a mental map structure. Output exactly this format:\n"
        "CONCEPT: <name> | <definition>\n"
        "  ASPECT: <name> | <definition>\n"
        "    ATTRIBUTE: <name>\n"
        "    BEHAVIOUR: <text>\n"
        "    PURPOSE: <text>\n"
        "  ASPECT: <name> | <definition>\n"
        "    ...\n"
        "CONCEPT: <name> | <definition>\n"
        "  ...\n"
        "\n"
        "Rules:\n"
        "- Each CONCEPT is a main idea within the topic\n"
        "- Each ASPECT is a sub-part of a concept\n"
        "- ATTRIBUTE is a quality of the concept/aspect\n"
        "- BEHAVIOUR is what it does\n"
        "- PURPOSE is what it's for\n"
        "- Output ONLY the structured breakdown, no extra commentary\n"
    )

    try:
        breakdown = await run_in_threadpool(
            cleanup.converse,
            [{"role": "user", "content": breakdown_prompt}],
        )
    except Exception as e:
        raise HTTPException(502, f"AI breakdown failed: {e}")

    # Parse the breakdown into nodes
    nodes = []
    node_seq = 0
    current_concept = None
    current_aspect = None

    def add_node(label, ntype, level, concept_path=None, **kwargs):
        nonlocal node_seq
        node_seq += 1
        node = {
            "id": "gen-" + str(node_seq),
            "label": label,
            "type": ntype,
            "level": level,
            "x": 100 + (node_seq % 15) * 120,
            "y": 100 + (node_seq // 15) * 120,
            "fromAI": True,
        }
        if concept_path:
            node["concept_path"] = concept_path
        node.update(kwargs)
        return node

    for line in breakdown.split("\n"):
        line = line.strip()
        if not line:
            continue

        if line.upper().startswith("CONCEPT:"):
            rest = line[len("CONCEPT:"):].strip()
            if "|" in rest:
                name, definition = rest.split("|", 1)
                name = name.strip()
                definition = definition.strip()
            else:
                name = rest.strip()
                definition = ""
            current_concept = name
            current_aspect = None
            nodes.append(add_node(name, "concept", 2, concept_path=[topic, name],
                                  definition=definition, purpose=""))

        elif line.upper().startswith("ASPECT:"):
            rest = line[len("ASPECT:"):].strip()
            if "|" in rest:
                name, definition = rest.split("|", 1)
                name = name.strip()
                definition = definition.strip()
            else:
                name = rest.strip()
                definition = ""
            current_aspect = name
            cp = [topic, current_concept, name] if current_concept else [topic, name]
            nodes.append(add_node(name, "aspect", 3, concept_path=cp,
                                  definition=definition, purpose=""))

        elif line.upper().startswith("ATTRIBUTE:"):
            name = line[len("ATTRIBUTE:"):].strip()
            cp = [topic, current_concept, current_aspect] if current_aspect else \
                 [topic, current_concept] if current_concept else [topic]
            nodes.append(add_node("Attribute: " + name, "detail", 4,
                                  concept_path=cp, kind="attribute", text=name))

        elif line.upper().startswith("BEHAVIOUR:"):
            text = line[len("BEHAVIOUR:"):].strip()
            cp = [topic, current_concept, current_aspect] if current_aspect else \
                 [topic, current_concept] if current_concept else [topic]
            nodes.append(add_node("Behaviour: " + text[:60], "detail", 4,
                                  concept_path=cp, kind="behaviour", text=text))

        elif line.upper().startswith("PURPOSE:"):
            text = line[len("PURPOSE:"):].strip()
            cp = [topic, current_concept, current_aspect] if current_aspect else \
                 [topic, current_concept] if current_concept else [topic]
            nodes.append(add_node("Purpose: " + text[:60], "detail", 4,
                                  concept_path=cp, kind="purpose", text=text))

    # Add the topic root node
    topic_node = add_node(topic, "topic", 1, concept_path=[topic],
                          definition=source_text[:200], purpose="")
    nodes.insert(0, topic_node)

    # Group by level
    levels = {1: [], 2: [], 3: [], 4: []}
    for n in nodes:
        levels[n["level"]].append(n)

    return {
        "topic": topic,
        "levels": levels,
        "counts": {k: len(v) for k, v in levels.items()},
        "total_nodes": len(nodes),
    }


class TalkRequest(BaseModel):
    message: str = Field(max_length=4000)
    chat_id: str | None = None


@app.get("/chat")
async def chat_page():
    return FileResponse(STATIC_DIR / "chat.html")


@app.get("/api/chat/latest")
async def latest_chat():
    return {"chat": chats.latest()}


@app.post("/api/chat")
async def talk(req: TalkRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(400, "Say something first")
    try:
        chat = chats.load(req.chat_id) if req.chat_id else None
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not cleanup.available():
        raise HTTPException(503, "Groq AI is not available (missing GROQ_API_KEY)")
    try:
        reply = await run_in_threadpool(
            harness.answer,
            message,
            session_id=chat["id"] if chat else None,
            context=chats.context(chat, message) if chat else None,
        )
    except Exception as e:
        raise HTTPException(502, f"AI chat failed: {e}")
    return {
        "chat_id": chats.save_turn(chat["id"] if chat else None, message, reply.reply),
        "reply": reply.reply,
        "process_steps": [
            {"step": s.step, "name": s.name, "status": s.status, "detail": s.detail}
            for s in reply.process_steps
        ],
    }


class RenameRequest(BaseModel):
    title: str = Field(max_length=80)


def _chat_or_error(action, chat_id, *args):
    try:
        result = action(chat_id, *args)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not result:
        raise HTTPException(404, "Chat not found")
    return result


@app.get("/api/chats")
async def all_chats():
    return {"chats": chats.list_chats()}


@app.get("/api/chat/{chat_id}")
async def one_chat(chat_id: str):
    return {"chat": _chat_or_error(chats.load, chat_id)}


@app.patch("/api/chat/{chat_id}")
async def rename_chat(chat_id: str, req: RenameRequest):
    if not req.title.strip():
        raise HTTPException(400, "Give the chat a name")
    _chat_or_error(chats.rename, chat_id, req.title.strip())
    return {"ok": True}


@app.delete("/api/chat/{chat_id}")
async def delete_chat(chat_id: str):
    _chat_or_error(chats.delete, chat_id)
    return {"ok": True}


audio_jobs.register(app, _load_book)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
