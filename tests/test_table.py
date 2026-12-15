from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from sphinx.errors import ConfigError

from sphinx_graph.table.info import Info
from sphinx_graph.table.state import State
from sphinx_graph.vertex.query import QUERIES
from sphinx_graph.vertex.state import DuplicateIdError

if TYPE_CHECKING:
    from sphinx.application import Sphinx


@pytest.mark.sphinx(testroot="table", warningiserror=True)
def test_it_builds(app: Sphinx) -> None:
    app.build()


@pytest.mark.sphinx(testroot="table-query", warningiserror=True)
def test_query_builds(app: Sphinx) -> None:
    app.build()


@pytest.mark.sphinx(testroot="table-query", warningiserror=True)
def test_query_config_does_not_mutate_builtin_queries(app: Sphinx) -> None:
    # regression test: user-configured queries must not leak into the global
    # registry, where they would persist across Sphinx projects in one process.
    app.build()

    assert QUERIES.keys() == {"noop"}


@pytest.mark.sphinx(testroot="table-query-unknown", warningiserror=True)
def test_query_unknown_fails(app: Sphinx) -> None:
    with pytest.raises(
        ConfigError,
        match="no query registered with name 'unknown'",
    ):
        app.build()


def test_duplicate_tables_not_allowed() -> None:
    state = State(tables={})
    uuid = uuid4()

    state.insert(uuid, info=Info(docname="docname", query=None, args={}))

    with pytest.raises(
        DuplicateIdError,
        match=r"^Vertex table .* already exists.$",
    ):
        # try to insert an existing uuid
        state.insert(uuid, info=Info(docname="docname", query=None, args={}))
