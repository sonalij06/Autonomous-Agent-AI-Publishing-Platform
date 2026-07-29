"""
agent.py — ADK entrypoint for blog_agent.
Imports root_agent from app.agents (single source of truth).
"""
import os, sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from app.agents import root_agent
