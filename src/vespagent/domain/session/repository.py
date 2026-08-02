"""Repository protocol for the Session aggregate (CLAUDE.md §10, 2026-06-05).

A `Protocol` (not an ABC) so infrastructure adapters satisfy it structurally, keeping
the domain free of any import from the infrastructure layer.
"""

from typing import Protocol
from uuid import UUID

from vespagent.domain.session.root import Session


class SessionRepository(Protocol):
    """Persistence contract for the `Session` aggregate.

    The infrastructure layer provides a concrete adapter (SQLite, file, in-memory for
    tests). The domain and application layers depend only on this protocol.
    """

    def save(self, session: Session) -> None:  # noqa: F841
        """Persist a new session or overwrite an existing one with the same `id`.

        Args:
            session: The aggregate root to store.
        """
        ...

    def get(self, session_id: UUID) -> Session:
        """Load a session by its stable identity.

        Args:
            session_id: The `UUID` assigned at creation.

        Returns:
            The stored `Session`.

        Raises:
            SessionNotFoundError: If no session with that id has been saved.
        """
        ...

    def exists(self, session_id: UUID) -> bool:
        """Return whether a session with the given id has been saved.

        Args:
            session_id: The id to check.

        Returns:
            `True` if the session is present, `False` otherwise.
        """
        ...

    def list_ids(self) -> list[UUID]:
        """Return the ids of every saved session.

        Returns:
            The stored session ids, in no guaranteed order.
        """
        ...
