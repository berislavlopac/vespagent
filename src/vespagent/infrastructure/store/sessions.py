"""File-based Session store (CLAUDE.md §4, §9 step 7 — session slice).

One pretty-printed JSON file per session, named `<session-id>.json`, so saved
interviews double as human-readable development artifacts: inspect a transcript with
any editor or `jq`, or hand one to a reviewer to judge where the conversation drifted.
"""

from pathlib import Path
from uuid import UUID

from vespagent.domain.exceptions import SessionNotFoundError
from vespagent.domain.session import Session


class FileSessionRepository:
    """Stores each `Session` as a JSON file in a directory.

    Satisfies the `SessionRepository` protocol structurally. Writes go to a temporary
    sibling first and are moved into place, so a crash mid-write never leaves a
    truncated session file behind.
    """

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def save(self, session: Session) -> None:
        """Persist a new session or overwrite an existing one with the same `id`.

        Creates the storage directory on first use.

        Args:
            session: The aggregate root to store.
        """
        self._directory.mkdir(parents=True, exist_ok=True)
        target = self._path(session.id)
        scratch = target.with_suffix(".json.tmp")
        scratch.write_text(session.model_dump_json(indent=2), encoding="utf-8")
        scratch.replace(target)

    def get(self, session_id: UUID) -> Session:
        """Load a session by its stable identity.

        Args:
            session_id: The `UUID` assigned at creation.

        Returns:
            The stored `Session`.

        Raises:
            SessionNotFoundError: If no session with that id has been saved.
        """
        path = self._path(session_id)
        if not path.is_file():
            raise SessionNotFoundError(session_id)
        return Session.model_validate_json(path.read_text(encoding="utf-8"))

    def exists(self, session_id: UUID) -> bool:
        """Return whether a session with the given id has been saved.

        Args:
            session_id: The id to check.

        Returns:
            `True` if the session is present, `False` otherwise.
        """
        return self._path(session_id).is_file()

    def list_ids(self) -> list[UUID]:
        """Return the ids of every saved session.

        Returns:
            The stored session ids, in no guaranteed order. Files whose names are not
            valid UUIDs are ignored.
        """
        if not self._directory.is_dir():
            return []
        ids = []
        for path in self._directory.glob("*.json"):
            try:
                ids.append(UUID(path.stem))
            except ValueError:
                continue
        return ids

    def _path(self, session_id: UUID) -> Path:
        return self._directory / f"{session_id}.json"
