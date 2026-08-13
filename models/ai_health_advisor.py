"""
Shim for the AI Health Advisor.

The real implementation was merged into the monorepo under
AI-Health-Advisor/Code/ai_health_advisor.py (it imports chromadb, langchain, and
its sibling modules utils / vector_db_rag / vector_db_ingest). This module
re-exports it under the old models.ai_health_advisor path so existing imports in
api.py and app.py keep working.
"""

import os
import sys

_AI_CODE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'AI-Health-Advisor', 'Code'
)
if _AI_CODE_DIR not in sys.path:
    # Append (rather than prepend) so the nested AI-Health-Advisor/Code/utils.py
    # does not shadow the repository-root ``utils`` package during tests.
    sys.path.append(_AI_CODE_DIR)

from ai_health_advisor import HealthAdvisor, HealthAdvisorV2  # noqa: E402
