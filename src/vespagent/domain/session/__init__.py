"""The Session aggregate (CLAUDE.md §4).

Everything for one aggregate lives in its own package: the aggregate root entity, the
value objects it holds, and its repository protocol.
"""

from vespagent.domain.session.repository import SessionRepository
from vespagent.domain.session.root import Session, SessionState, Turn

__all__ = [
    "Session",
    "SessionRepository",
    "SessionState",
    "Turn",
]
