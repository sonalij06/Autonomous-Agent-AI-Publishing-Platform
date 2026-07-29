"""Blog generation pipeline — runs agents with auto-retry and stores results."""
from __future__ import annotations

import asyncio, json, logging, os, uuid
from datetime import datetime
from typing import Any, Dict, Optional

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

from app.agents import root_agent
from app.config import OUTPUT_DIR
from app.models import AgentProgress, AgentStatus, BlogResponse

logger = logging.getLogger(__name__)
_jobs: Dict[str, BlogResponse] = {}


def _update(r: BlogResponse, name: str, status: AgentStatus, msg="", preview=""):
    for ap in r.agent_progress:
        if ap.agent_name == name:
            ap.status, ap.message = status, msg
            ap.output_preview = preview[:300] if preview else None
            return
    r.agent_progress.append(AgentProgress(
        agent_name=name, status=status, message=msg,
        output_preview=preview[:300] if preview else None,
    ))


def _save(job_id: str, content: str, seo: dict, images: dict) -> Dict[str, str]:
    d = os.path.join(OUTPUT_DIR, job_id)
    os.makedirs(d, exist_ok=True)
    urls: Dict[str, str] = {}

    md_path = os.path.join(d, "blog.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(content)
    urls["markdown"] = md_path

    try:
        import markdown as md_lib
        body = md_lib.markdown(content, extensions=["extra", "toc"])
        html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/>
<meta name="description" content="{seo.get('meta_description','')}"/>
<title>{seo.get('meta_title','Blog')}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:800px;margin:3rem auto;padding:0 1.5rem;line-height:1.7}}
h1{{color:#6c63ff}}h2{{color:#5a55e0;border-bottom:2px solid #eee;padding-bottom:.4rem}}
blockquote{{border-left:4px solid #6c63ff;padding:.5rem 1rem;background:#f5f4ff;margin:1rem 0}}
code{{background:#f0f0f8;padding:.2em .4em;border-radius:4px}}</style>
</head><body>{body}</body></html>"""
        hp = os.path.join(d, "blog.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(html)
        urls["html"] = hp
    except Exception as e:
        logger.warning("HTML export failed: %s", e)

    with open(os.path.join(d, "seo_metadata.json"), "w", encoding="utf-8") as f:
        json.dump(seo, f, indent=2)
    with open(os.path.join(d, "image_suggestions.json"), "w", encoding="utf-8") as f:
        json.dump(images, f, indent=2)

    return urls


async def generate_blog(topic: str, audience: str = "general readers",
                        tone: str = "conversational", export_format: str = "markdown") -> str:
    job_id = str(uuid.uuid4())
    _jobs[job_id] = BlogResponse(job_id=job_id, topic=topic, status="running")
    asyncio.create_task(_run(job_id, topic, audience, tone, export_format))
    return job_id


async def _run(job_id: str, topic: str, audience: str, tone: str, export_format: str):
    r = _jobs[job_id]
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            svc = InMemorySessionService()
            session = await svc.create_session(app_name="blog-system", user_id="user")
            runner = Runner(agent=root_agent, app_name="blog-system", session_service=svc)

            msg = (f"Topic: {topic}\nAudience: {audience}\nTone: {tone}\n"
                   f"Date: {datetime.now().strftime('%Y-%m-%d')}\n"
                   "Generate a complete, publication-ready blog post through the full pipeline.")

            content, text = "", ""
            seo: Dict[str, Any] = {}
            images: Dict[str, Any] = {}

            _update(r, "BloggerOrchestrator", AgentStatus.running, "Pipeline started")

            async for event in runner.run_async(
                user_id="user", session_id=session.id,
                new_message=Content(role="user", parts=[Part(text=msg)]),
            ):
                name = getattr(event, "author", "Unknown")
                text = ""
                if hasattr(event, "content") and event.content:
                    for p in event.content.parts:
                        if hasattr(p, "text") and p.text:
                            text += p.text
                if not text:
                    continue

                _update(r, name, AgentStatus.running, "Processing…", text)

                if "SEOMedia" in name or "SEOAgent" in name:
                    try:
                        seo = json.loads(text.strip().lstrip("```json").rstrip("```").strip())
                    except Exception:
                        seo = {"raw": text}
                elif "ContentCreator" in name or "BlogWriter" in name:
                    content = text

                _update(r, name, AgentStatus.completed, "Done", text)

            if not content:
                content = text or "(No content generated)"

            urls = _save(job_id, content, seo, images)
            r.content, r.seo_metadata, r.image_suggestions = content, seo, images
            r.export_urls, r.status = urls, "completed"
            _update(r, "BloggerOrchestrator", AgentStatus.completed, "All agents finished!")
            break

        except Exception as exc:
            err_str = str(exc)
            if "RESOURCE_EXHAUSTED" in err_str or "429" in err_str:
                if attempt < max_attempts:
                    logger.warning("Rate limit hit, pausing 15s before retry (attempt %d/%d)...", attempt, max_attempts)
                    _update(r, "BloggerOrchestrator", AgentStatus.running, f"Rate limit reached — waiting 15s (attempt {attempt}/{max_attempts})…")
                    await asyncio.sleep(15)
                    continue
            logger.exception("Pipeline failed: %s", exc)
            r.status, r.error = "failed", err_str
            _update(r, "BloggerOrchestrator", AgentStatus.failed, err_str)
            break


def get_job(job_id: str) -> Optional[BlogResponse]:
    return _jobs.get(job_id)

def list_jobs() -> list[BlogResponse]:
    return list(reversed(list(_jobs.values())))
