"""Lifecycle events specific to the Vertex node."""

from __future__ import annotations

from typing import TYPE_CHECKING

from docutils import nodes

from sphinx_graph.vertex import layout
from sphinx_graph.vertex.info import Info, InfoParsed
from sphinx_graph.vertex.node import VertexNode
from sphinx_graph.vertex.state import GraphDomain, State

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from sphinx.application import Sphinx
    from sphinx.builders import Builder
    from sphinx.environment import BuildEnvironment


def vertex_reference(
    builder: Builder,
    from_docname: str,
    vertices: Mapping[str, Info],
    target_uid: str,
) -> nodes.reference:
    """Construct a reference to a vertex.

    Args:
        builder: The current sphinx 'builder'
        from_docname: The name of the document where the reference is located (the
            source)
        vertices: A mapping from vertex UID to vertex Info
        target_uid: The UID of the target vertex

    Returns:
        A nodes.reference, ready for insertion into the document
    """
    uri = builder.get_relative_uri(from_docname, vertices[target_uid].docname)
    refuri = f"{uri}#{target_uid}"
    reference = nodes.reference(refuri=refuri)
    reference.append(nodes.Text(target_uid))
    return reference


def relative_uris(
    builder: Builder,
    from_docname: str,
    vertices: Mapping[str, Info],
    target_uids: Iterable[str],
) -> Iterable[nodes.reference]:
    """Iterate over node UIDs and convert them to relative URIs."""
    return (
        vertex_reference(builder, from_docname, vertices, target_uid)
        for target_uid in target_uids
        if target_uid in vertices  # <-- guard missing vertices
    )


def displayed_links(state: State) -> dict[str, list[tuple[str, str]]]:
    """Map each vertex to the (uid, docname) of each of its parents and children."""
    vertices = state.vertices
    return {
        uid: [
            (relative, vertices[relative].docname)
            for relative in [*info.parents, *state.children(uid)]
        ]
        for uid, info in vertices.items()
    }


def clear_outdated(_app: Sphinx, env: BuildEnvironment, docnames: list[str]) -> None:
    """Clear out the documents which are about to be read.

    Serial builds otherwise clear each document immediately before reading it, so a
    vertex which moved between two documents could clash with its own stale entry.
    """
    GraphDomain.get(env).clear_docs(set(docnames))


def update_graph(_app: Sphinx, env: BuildEnvironment) -> list[str]:
    """Build and check the graph, once all documents have been read.

    Returns:
        the documents to rewrite because the links or tables they display have changed
    """
    domain = GraphDomain.get(env)
    old = domain.graph_data.state
    new = domain.update_state()

    old_links = displayed_links(old)
    outdated = {
        new.vertices[uid].docname
        for uid, links in displayed_links(new).items()
        if links != old_links.get(uid)
    }
    # a query may use any information about any vertex (including their order), so any
    # change affects every table
    if list(new.vertices.items()) != list(old.vertices.items()):
        outdated |= domain.graph_data.table_docs
    return sorted(outdated)


def process(app: Sphinx, doctree: nodes.document, _fromdocname: str) -> None:
    """Process Vertex nodes by formatting and adding links to graph neighbours."""
    builder = app.builder
    state = State.read(app.env)
    for vertex_node in doctree.findall(VertexNode):
        uid = vertex_node["graph_uid"]
        info = state.vertices[uid]
        [parents, children] = [
            relative_uris(builder, info.docname, state.vertices, uids)
            for uids in [info.parents.keys(), state.children(uid)]
        ]
        parsed_info = InfoParsed(
            content=vertex_node.deepcopy(),
            parents=parents,
            children=children,
            tags=info.tags,
        )
        vertex_node.replace_self(
            layout.apply_formatting(
                uid,
                parsed_info,
                info.config.layout,
            ),
        )


def register(app: Sphinx) -> None:
    """Register the vertex directive lifecycle events."""
    app.connect("env-before-read-docs", clear_outdated)
    app.connect("env-updated", update_graph)
    app.connect("doctree-resolved", process)
