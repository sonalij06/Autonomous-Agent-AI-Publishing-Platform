# 🚀 Autonomous 7-Agent AI Publishing Platform

> Built with **Google ADK (Agent Development Kit)** and **Google Gemini LLMs**.

An enterprise-grade multi-agent content generation platform that transforms a topic into a fully researched, structured, written, SEO-optimized, and visually illustrated blog post.

---

## 🧠 System Architecture

The workflow operates under a master **`BloggerOrchestrator`** agent using a combination of **`SequentialAgent`** execution and **`LoopAgent`** feedback loops:

```mermaid
graph TD
    Root[BloggerOrchestrator] --> Research[1. ResearchAgent]
    Root --> PlannerLoop[2. PlannerLoop]
    PlannerLoop --> BlogPlanner[BlogPlannerAgent]
    PlannerLoop --> OutlineChecker[OutlineCheckerAgent]
    Root --> WriterLoop[3. WriterLoop]
    WriterLoop --> BlogWriter[BlogWriterAgent]
    WriterLoop --> ContentChecker[ContentCheckerAgent]
    Root --> SEO[4. SEOAgent]
    Root --> ImageSuggester[5. ImageSuggesterAgent]
```

### 🤖 The 7 Autonomous Agents:
1. 🔬 **`ResearchAgent`**: Extracts background facts, statistics, LSI keywords, and competitor angles.
2. 📐 **`BlogPlannerAgent`**: Drafts structured outlines with section H2s and subheadings.
3. 🔎 **`OutlineCheckerAgent`**: Evaluates outline completeness inside `PlannerLoop`.
4. ✍️ **`BlogWriterAgent`**: Writes 1200-1800 word blog posts in clean Markdown.
5. 🛡️ **`ContentCheckerAgent`**: Performs tone verification & editorial review inside `WriterLoop`.
6. 🎯 **`SEOAgent`**: Generates `meta_title`, `meta_description`, `url_slug`, tags, and schema.
7. 🖼️ **`ImageSuggesterAgent`**: Recommends hero image concepts, section image placements, alt text, and Unsplash search queries.

---

## ✨ Key Features

- 🔄 **Self-Correcting Feedback Loops**: Uses `LoopAgent` to evaluate and auto-correct outlines and written content.
- 🛡️ **Free-Tier Quota Resilience**: Built-in 15s automatic exponential backoff retry handling for `429 RESOURCE_EXHAUSTED` responses with dynamic model switching (`gemini-3.5-flash`).
- 🖼️ **Saved Image Integration**: Automatically embeds local image assets directly into exported Markdown (`blog.md`) and styled HTML (`blog.html`).
- 🌐 **Interactive ADK Web UI**: Native visual graph visualization and session debugging server running on `http://localhost:8000`.

---

## 🛠️ Quickstart Guide

### Prerequisites
- Python 3.10+
- Google Gemini API Key ([Get an API key](https://aistudio.google.com/app/apikey))

### 1. Setup Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
MODEL_NAME=gemini-3.5-flash
MAX_RETRIES=1
```

### 3. Launch ADK Web Dashboard
```powershell
.\.venv\Scripts\adk.exe web --host 0.0.0.0 --port 8000 .
```
Access the dashboard at **[http://localhost:8000](http://localhost:8000)** and select `blog_agent`.

### 4. Run via Command Line (CLI)
```powershell
python cli.py "DevOps with AIOps and AI Agents"
```

---

## 📁 Project Directory Structure

```text
enhanced-multi-agent-blog/
├── .env                  # API Key & Model Configuration
├── .gitignore            # Git ignore rules
├── README.md             # Project Documentation
├── blog_agent/           # ADK App Package
│   ├── __init__.py
│   └── agent.py          # Root Agent Entrypoint
├── app/                  # Application Core
│   ├── agents.py         # 7 Agent Definitions & Loops
│   ├── config.py         # Config & Environment Parser
│   ├── models.py         # Pydantic Output Schemas
│   └── pipeline.py       # Orchestration & Export Pipeline
├── artifacts/            # Output Artifacts & Saved Images
│   └── generated_output/
│       ├── blog.md       # Markdown Blog Post
│       ├── blog.html     # Styled HTML Blog Post
│       ├── seo_metadata.json
│       ├── image_suggestions.json
│       └── images/       # Saved Blog Image Assets
└── cli.py                # Command Line Interface
```

---

## 📄 License
MIT License
