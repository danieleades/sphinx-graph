"""Shared state for the sphinx-graph extension."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING

from sphinx.util import logging

from sphinx_graph.vertex.state import DuplicateIdError

if TYPE_CHECKING:
    from collections.abc import Collection, Generator
    from uuid import UUID

    from sphinx.application import Sphinx
    from sphinx.environment import BuildEnvironment

    from sphinx_graph import table
    from sphinx_graph.table.info import Info

logger = logging.getLogger(__name__)

__all__ = [
    "State",
]


@dataclass
class State:
    """State object for Sphinx Graph vertex tables."""

    tables: dict[UUID, table.Info]

    def insert(self, uid: UUID, info: Info) -> None:
        """Insert a vertex into the context.

        Raises:
            DuplicateIdError: If the vertex already exists.
        """
        if uid in self.tables:
            err_msg = f"Vertex table {uid} already exists."
            raise DuplicateIdError(err_msg)
        self.tables[uid] = info

    @classmethod
    def read(cls, env: BuildEnvironment) -> State:
        """Get the State object for the given environment."""
        tables = getattr(env, "graph_tables", {})
        return State(tables)

    @classmethod
    @contextmanager
    def get(cls, env: BuildEnvironment) -> Generator[State, None, None]:
        """Get the State object for the given environment."""
        state = cls.read(env)
        try:
            yield state
        finally:
            env.graph_tables = state.tables  # type: ignore[attr-defined]


def purge(_app: Sphinx, env: BuildEnvironment, docname: str) -> None:
    """Clear out all stale tables from the given document."""
    with State.get(env) as state:
        stale = [uid for uid, info in state.tables.items() if info.docname == docname]
        for uid in stale:
            del state.tables[uid]


def merge(
    _app: Sphinx,
    env: BuildEnvironment,
    docnames: Collection[str],
    other: BuildEnvironment,
) -> None:
    """Merge the tables read by a worker during parallel builds."""
    with State.get(env) as state:
        for uid, info in State.read(other).tables.items():
            if info.docname in docnames:
                state.insert(uid, info)
