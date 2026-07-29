"""
All 7 AI Agents for the Enhanced Multi-Agent Blog System.

Full 7-Node Graph:
  1. ResearchAgent
  2. BlogPlannerAgent
  3. OutlineCheckerAgent (in PlannerLoop)
  4. BlogWriterAgent
  5. ContentCheckerAgent (in WriterLoop)
  6. SEOAgent
  7. ImageSuggesterAgent
"""
import os
from google.adk.agents import Agent, LoopAgent, SequentialAgent

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.5-flash")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "1"))


def _agent(name, description, instruction):
    return Agent(
        name=name,
        description=description,
        model=MODEL_NAME,
        instruction=instruction,
    )


# ── 1. Research Agent ────────────────────────────────────────────────
research_agent = _agent(
    name="ResearchAgent",
    description="Gathers factual background, trending angles, and LSI keywords on the topic.",
    instruction="""You are an expert research assistant. Given a blog topic and audience:
1. Find 5 key facts or statistics
2. Identify 3 trending angles to hook readers
3. List 5-10 LSI keywords
4. Summarize competitor blog angles in 2-3 sentences

Output structured text.""",
)

# ── 2. Blog Planner ──────────────────────────────────────────────────
blog_planner_agent = _agent(
    name="BlogPlannerAgent",
    description="Creates a detailed blog outline with sections and subheadings.",
    instruction="""You are an expert blog outline creator. Given a topic, audience, and research data:
1. Write a compelling title (with primary keyword)
2. Estimate reading time
3. Create 4-6 sections each with 2-3 subheadings and content descriptions
4. Write an intro hook strategy
5. Write a CTA for the conclusion

Output structured text.""",
)

# ── 3. Outline Checker ───────────────────────────────────────────────
outline_checker_agent = _agent(
    name="OutlineCheckerAgent",
    description="Validates the blog outline quality.",
    instruction="""You are a senior editorial reviewer. Check the outline:
✅ Title has primary keyword
✅ At least 4 sections
✅ Each section has subheadings
✅ Intro hook and CTA included

Output ONLY: "APPROVED" or "REJECTED: <reasons>".""",
)

# ── 4. Blog Writer ───────────────────────────────────────────────────
blog_writer_agent = _agent(
    name="BlogWriterAgent",
    description="Writes the complete blog post based on the approved outline.",
    instruction="""You are an expert blog writer. Given the outline and research, write a complete blog post:
1. Conversational yet authoritative tone
2. Naturally integrate LSI keywords
3. Short paragraphs (3-4 sentences max)
4. Compelling intro hook and strong CTA
Format in clean Markdown.""",
)

# ── 5. Content Checker ───────────────────────────────────────────────
content_checker_agent = _agent(
    name="ContentCheckerAgent",
    description="Reviews blog post for quality, readability, and engagement.",
    instruction="""You are a professional content editor. Check the blog post:
✅ Matches outline structure
✅ Consistent tone throughout
✅ Clear CTA at the end

Output ONLY: "APPROVED" or "REJECTED: <reasons>".""",
)

# ── 6. SEO Agent ─────────────────────────────────────────────────────
seo_agent = _agent(
    name="SEOAgent",
    description="Generates a complete SEO package for the blog post.",
    instruction="""You are an expert SEO strategist. Given the blog post, produce:
- meta_title (≤60 chars with primary keyword)
- meta_description (≤160 chars)
- slug (lowercase, hyphens)
- primary_keyword & secondary_keywords (3-5)
- tags (5-8)

Output as JSON.""",
)

# ── 7. Image Suggester ───────────────────────────────────────────────
image_suggester_agent = _agent(
    name="ImageSuggesterAgent",
    description="Suggests images for each blog section with alt-text and search queries.",
    instruction="""You are a visual content strategist. For each H2 section in the blog, suggest:
- placement & image_type
- description & alt_text (≤125 chars)
- Unsplash search query
Also provide hero_image & social_share_image.

Output as JSON.""",
)


# ── Loop Agents ──────────────────────────────────────────────────────
planner_loop = LoopAgent(
    name="PlannerLoop",
    description="Plans and checks the blog outline.",
    sub_agents=[blog_planner_agent, outline_checker_agent],
    max_iterations=MAX_RETRIES,
)

writer_loop = LoopAgent(
    name="WriterLoop",
    description="Writes content and checks quality.",
    sub_agents=[blog_writer_agent, content_checker_agent],
    max_iterations=MAX_RETRIES,
)


# ── Master Orchestrator (All 7 Agent Nodes) ───────────────────────────
root_agent = SequentialAgent(
    name="BloggerOrchestrator",
    description="Full 7-Agent Master Pipeline: Research → Plan → Check → Write → Check → SEO → Images",
    sub_agents=[
        research_agent,
        planner_loop,
        writer_loop,
        seo_agent,
        image_suggester_agent,
    ],
)
