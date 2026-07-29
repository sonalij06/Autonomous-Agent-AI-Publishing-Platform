"""
CLI Interface for the Multi-Agent Blog System.
"""
import argparse, asyncio, os, sys
from dotenv import load_dotenv

load_dotenv()

from app.pipeline import generate_blog, get_job


async def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Blog System CLI")
    parser.add_argument("topic", help="Blog topic")
    parser.add_argument("--audience", default="general readers", help="Target audience")
    parser.add_argument("--tone", default="conversational", help="Tone of voice")
    parser.add_argument("--format", default="markdown", choices=["markdown", "html"], help="Export format")
    args = parser.parse_args()

    print(f"Starting blog generation for topic: '{args.topic}'...")
    job_id = await generate_blog(args.topic, args.audience, args.tone, args.format)

    while True:
        await asyncio.sleep(2)
        job = get_job(job_id)
        if not job:
            continue
        if job.status == "completed":
            print("\nBlog post generated successfully!")
            print(f"Markdown saved at: {job.export_urls.get('markdown')}")
            if job.export_urls.get("html"):
                print(f"HTML saved at: {job.export_urls.get('html')}")
            break
        elif job.status == "failed":
            print(f"\nGeneration failed: {job.error}")
            sys.exit(1)
        else:
            last_msg = job.agent_progress[-1].message if job.agent_progress else "Running..."
            print(f"Progress: {last_msg}")


if __name__ == "__main__":
    asyncio.run(main())
