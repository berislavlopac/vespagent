"""Layer-1 tests for the file-based session store (CLAUDE.md §5 L1).

Round-trips real files through a `tmp_path` directory — no LLM, no stubbing needed;
the adapter's whole job is filesystem I/O.
"""

from uuid import uuid4

import pytest

from vespagent.domain.exceptions import SessionNotFoundError
from vespagent.domain.model import DomainModel
from vespagent.domain.session import Session
from vespagent.infrastructure.store.sessions import FileSessionRepository


def _session(subject: str = "order fulfilment") -> Session:
    return Session(domain_model=DomainModel(subject=subject))


class TestSave:
    def test_save_creates_the_directory_on_first_use(self, tmp_path):
        directory = tmp_path / "nested" / "sessions"
        FileSessionRepository(directory).save(_session())
        assert directory.is_dir()

    def test_save_writes_one_json_file_named_after_the_session_id(self, tmp_path):
        session = _session()
        FileSessionRepository(tmp_path).save(session)
        assert (tmp_path / f"{session.id}.json").is_file()

    def test_save_leaves_no_scratch_files_behind(self, tmp_path):
        FileSessionRepository(tmp_path).save(_session())
        assert list(tmp_path.glob("*.tmp")) == []

    def test_save_overwrites_an_existing_session(self, tmp_path):
        repository = FileSessionRepository(tmp_path)
        session = _session()
        repository.save(session)
        session.record_expert_turn("An update.")
        repository.save(session)
        assert repository.get(session.id).turn_count == 1


class TestGet:
    def test_get_round_trips_a_saved_session(self, tmp_path):
        repository = FileSessionRepository(tmp_path)
        session = _session(subject="returns processing")
        session.record_facilitator_turn("Where shall we begin?")
        session.record_expert_turn("With returns.")
        repository.save(session)
        loaded = repository.get(session.id)
        assert loaded == session
        assert loaded.domain_model.subject == "returns processing"
        assert [t.content for t in loaded.transcript] == [
            "Where shall we begin?",
            "With returns.",
        ]

    def test_get_refuses_an_unknown_id(self, tmp_path):
        with pytest.raises(SessionNotFoundError):
            FileSessionRepository(tmp_path).get(uuid4())


class TestExists:
    def test_exists_is_true_for_a_saved_session(self, tmp_path):
        repository = FileSessionRepository(tmp_path)
        session = _session()
        repository.save(session)
        assert repository.exists(session.id)

    def test_exists_is_false_for_an_unknown_id(self, tmp_path):
        assert not FileSessionRepository(tmp_path).exists(uuid4())


class TestListIds:
    def test_list_ids_returns_every_saved_session(self, tmp_path):
        repository = FileSessionRepository(tmp_path)
        sessions = [_session(), _session()]
        for session in sessions:
            repository.save(session)
        assert sorted(repository.list_ids()) == sorted(s.id for s in sessions)

    def test_list_ids_is_empty_before_anything_is_saved(self, tmp_path):
        assert FileSessionRepository(tmp_path / "missing").list_ids() == []

    def test_list_ids_ignores_files_not_named_after_a_uuid(self, tmp_path):
        repository = FileSessionRepository(tmp_path)
        session = _session()
        repository.save(session)
        (tmp_path / "notes.json").write_text("{}", encoding="utf-8")
        assert repository.list_ids() == [session.id]
