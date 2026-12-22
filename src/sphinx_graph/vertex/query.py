"""Queries used to filter and sort vertices for display."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from types import MappingProxyType
from typing import Concatenate

from sphinx_graph.vertex.state import State

# queries may also accept arguments, which are passed from the body of the directive
Query = Callable[Concatenate[State, ...], Iterable[str]]


def noop(state: State) -> Iterable[str]:
    """Simply returns all vertices, in the same order as they arrive."""
    return state.vertices.keys()


QUERIES: Mapping[str, Query] = MappingProxyType(
    {
        "noop": noop,
    },
)


DEFAULT_QUERY = "noop"
