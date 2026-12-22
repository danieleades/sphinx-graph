"""Shared state for the sphinx-graph extension."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, ClassVar, cast

import rustworkx as rx
from sphinx.domains import Domain
from sphinx.errors import DocumentError, SphinxError
from sphinx.util import logging

from sphinx_graph.vertex.info import Info

if TYPE_CHECKING:
    from collections.abc import Set as AbstractSet

    from sphinx.environment import BuildEnvironment

logger = logging.getLogger(__name__)

__all__ = [
    "GraphDomain",
    "State",
]


class DuplicateIdError(DocumentError):
    """Raised when a vertex with the same ID is added to the graph twice."""

    category = "Document Error"


def _duplicate_id_error(uid: str) -> DuplicateIdError:
    return DuplicateIdError(f"Vertex {uid} already exists.")


class State:
    """State object for Sphinx Graph vertices."""

    def __init__(
        self,
        vertices: dict[str, tuple[int, Info]],
        graph: rx.PyDiGraph[str, str | None],
    ) -> None:
        """Create a new state object."""
        self._vertices = vertices
        self._graph = graph

    @classmethod
    def read(cls, env: BuildEnvironment) -> State:
        """Read the State object for the given environment.

        This is a read-only view of the state. Changes will not be saved.
        """
        return GraphDomain.get(env).graph_data.state

    @property
    def graph(self) -> rx.PyDiGraph[str, str | None]:
        """A graph representing the relationships between vertices.

        Vertices in the graph are stored using 'node ids'. These can be retrieved using
        the `State.node_ids` mapping.
        """
        return self._graph

    @property
    def vertices(self) -> Mapping[str, Info]:
        """A mapping from vertex uid to vertex Info."""
        return Vertices(self._vertices)

    @property
    def node_ids(self) -> Mapping[str, int]:
        """A mapping from vertex uid to graph node ID."""
        return NodeIds(self._vertices)

    def children(self, uid: str) -> Iterable[str]:
        """Iterate over the children of the given node."""
        node_id, _info = self._vertices[uid]
        yield from self._graph.successors(node_id)

    def ancestors(self, uid: str) -> Iterable[str]:
        """Recursively find all direct parents and ancestors of the given node."""
        node_id = self.node_ids[uid]
        yield from (
            self.graph[anc_node_id] for anc_node_id in rx.ancestors(self.graph, node_id)
        )

    def descendants(self, uid: str) -> Iterable[str]:
        """Recursively find all direct children and descendants of the given node."""
        node_id = self.node_ids[uid]
        yield from (
            self.graph[desc_node_id]
            for desc_node_id in rx.descendants(self.graph, node_id)
        )


class Vertices(Mapping[str, Info]):
    """A dict-like view of vertex Info keyed by vertex ID."""

    def __init__(self, vertices: dict[str, tuple[int, Info]]) -> None:
        self._vertices = vertices

    def __getitem__(self, key: str) -> Info:
        _node_id, info = self._vertices[key]
        return info

    def __iter__(self) -> Iterator[str]:
        return iter(self._vertices)

    def __len__(self) -> int:
        return len(self._vertices)


class NodeIds(Mapping[str, int]):
    """A dict-like view of graph node IDs keyed by vertex ID."""

    def __init__(self, vertices: dict[str, tuple[int, Info]]) -> None:
        self._vertices = vertices

    def __getitem__(self, key: str) -> int:
        node_id, _info = self._vertices[key]
        return node_id

    def __iter__(self) -> Iterator[str]:
        return iter(self._vertices)

    def __len__(self) -> int:
        return len(self._vertices)


def build_and_check_graph(vertices: Mapping[str, Info]) -> State:
    """Build the graph from the collected vertices.

    Also checks the graph for consistency.
    """
    graph: rx.PyDiGraph[str, str | None] = rx.PyDiGraph()

    # sort by document, so that the order doesn't depend on which documents were re-read
    # (or on which parallel worker finished first)
    nodes = {
        uid: (graph.add_node(uid), info)
        for uid, info in sorted(vertices.items(), key=lambda item: item[1].docname)
    }
    build_graph_edges(nodes, graph)

    return State(nodes, graph)


def build_graph_edges(
    vertices: Mapping[str, tuple[int, Info]], graph: rx.PyDiGraph[str, str | None]
) -> None:
    """Build the graph from the list of vertices.

    This is called during setup, and doesn't need to be called again.
    """
    # add all 'parent' edges
    for uid, (node_id, info) in vertices.items():
        fingerprints_required = info.config.require_fingerprints
        for parent_uid, fingerprint in info.parents.items():
            try:
                parent_node_id, parent = vertices[parent_uid]
                graph.add_edge(parent_node_id, node_id, fingerprint)
            except KeyError as e:
                msg = (
                    f"vertex '{uid}' has a parent link to '{parent_uid}',"
                    f" but '{parent_uid}' doesn't exist"
                )
                logger.exception(msg)
                raise SphinxError(msg) from e
            if fingerprints_required and fingerprint is None:
                logger.warning(
                    f"link fingerprints are required, but {uid} doesn't have a"
                    f" fingerprint for its link to its parent {parent_uid}.\nthe"
                    f" fingerprint can be added by changing the parent reference on"
                    f" {uid} to '{parent_uid}:{parent.fingerprint}'.",
                )
            if fingerprint and fingerprint != parent.fingerprint:
                logger.warning(
                    f"suspect link found. vertex {uid} is linked to vertex"
                    f" {parent_uid} with a fingerprint of '{fingerprint}', but"
                    f" {parent_uid}'s fingerprint is '{parent.fingerprint}'.\n{uid}"
                    " should be reviewed, and the link fingerprint manually updated.",
                )
    cycles = [
        [graph[node_id] for node_id in node_ids] for node_ids in rx.simple_cycles(graph)
    ]
    if cycles:
        suffix = ", ".join(
            f"[{uids[0]} -> {' -> '.join(uids[1:])} -> {uids[0]}]" for uids in cycles
        )
        logger.warning(
            f"vertices must not have cyclic dependencies. cycles detected: {suffix}"
        )


@dataclass
class GraphData:
    """The data which is saved between builds.

    Args:
        vertices: The vertices collected from each document, keyed by UID
        state: The graph, as built from the vertices once all documents were read
        table_docs: The names of the documents which contain a vertex table
    """

    vertices: dict[str, Info] = field(default_factory=dict)
    state: State = field(default_factory=lambda: build_and_check_graph({}))
    table_docs: set[str] = field(default_factory=set)


class GraphDomain(Domain):
    """The Sphinx domain which stores the graph, and keeps it up to date.

    Sphinx saves the domain's data between builds, and calls `clear_doc` and
    `merge_domaindata` as documents are read.
    """

    name = "graph"
    label = "Graph"
    initial_data: ClassVar[dict[str, Any]] = {"graph": GraphData()}

    # a vertex UID which was read by more than one parallel worker, if any
    _duplicate_uid: str | None = None

    @classmethod
    def get(cls, env: BuildEnvironment) -> GraphDomain:
        """Get the domain for the given environment."""
        return cast("GraphDomain", env.get_domain(cls.name))

    @property
    def graph_data(self) -> GraphData:
        """The typed contents of this domain's data."""
        graph_data: GraphData = self.data["graph"]
        return graph_data

    def insert_vertex(self, uid: str, info: Info) -> None:
        """Insert a vertex.

        Raises:
            DuplicateIdError: If a vertex with the same ID already exists.
        """
        if uid in self.graph_data.vertices:
            raise _duplicate_id_error(uid)
        self.graph_data.vertices[uid] = info

    def clear_docs(self, docnames: AbstractSet[str]) -> None:
        """Remove everything which was read from the given documents."""
        data = self.graph_data
        data.vertices = {
            uid: info
            for uid, info in data.vertices.items()
            if info.docname not in docnames
        }
        data.table_docs -= docnames

    def clear_doc(self, docname: str) -> None:
        """Remove everything which was read from the given document."""
        self.clear_docs({docname})

    def merge_domaindata(
        self, docnames: AbstractSet[str], otherdata: dict[str, Any]
    ) -> None:
        """Merge the data from a parallel worker, which read the given documents.

        The worker also starts out with a copy of the main process's data, so anything
        from other documents is ignored.
        """
        data = self.graph_data
        other: GraphData = otherdata["graph"]
        for uid, info in other.vertices.items():
            if info.docname not in docnames:
                continue
            if uid in data.vertices:
                # Sphinx masks exceptions raised while merging with a KeyError, so
                # this is reported by `update_state` instead.
                self._duplicate_uid = uid
            data.vertices[uid] = info
        data.table_docs |= other.table_docs & docnames

    def update_state(self) -> State:
        """Build and check the graph, once all documents have been read.

        Raises:
            DuplicateIdError: If parallel workers read vertices with the same ID.
        """
        if self._duplicate_uid is not None:
            raise _duplicate_id_error(self._duplicate_uid)
        self.graph_data.state = build_and_check_graph(self.graph_data.vertices)
        return self.graph_data.state
