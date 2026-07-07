from collections.abc import Generator

import pytest
from sqlalchemy.orm import Session

from app.db import session as db_session


def test_get_db_yields_session() -> None:
    generator = db_session.get_db()

    db = next(generator)

    assert isinstance(db, Session)

    with pytest.raises(StopIteration):
        next(generator)


def test_get_db_closes_session(monkeypatch: pytest.MonkeyPatch) -> None:
    closed = False

    class DummySession:
        def close(self) -> None:
            nonlocal closed
            closed = True

    def fake_session_local() -> DummySession:
        return DummySession()

    monkeypatch.setattr(db_session, "SessionLocal", fake_session_local)

    generator: Generator[DummySession, None, None] = db_session.get_db()  # type: ignore[assignment]
    next(generator)

    with pytest.raises(StopIteration):
        next(generator)

    assert closed is True
