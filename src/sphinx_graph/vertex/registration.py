"""Registration of the vertex node, directive, and events."""

from typing import TYPE_CHECKING

from docutils import nodes

from . import events
from .directive import Directive
from .node import VertexNode

if TYPE_CHECKING:
    from sphinx.application import Sphinx
    from sphinx.writers.manpage import ManualPageTranslator
    from sphinx.writers.texinfo import TexinfoTranslator


def visit_node(_self: nodes.GenericNodeVisitor, _node: nodes.Node) -> None:
    """Visits the Vertex node.

    This method is a no-op
    """


def depart_node(_self: nodes.GenericNodeVisitor, _node: nodes.Node) -> None:
    """Visits the Vertex node.

    This method is a no-op
    """


def visit_node_man(self: ManualPageTranslator, node: nodes.Element) -> None:
    """Visits the Vertex node when writing man pages.

    Starts the content on a new line, since roff requests are only recognised there.
    The writer doesn't separate the first paragraph of a node from preceding text, so
    that must be done here.
    """
    self.ensure_eol()
    if node.children and isinstance(node[0], nodes.paragraph):
        self.body.append(".sp\n")


def visit_node_texinfo(self: TexinfoTranslator, _node: nodes.Element) -> None:
    """Visits the Vertex node when writing Texinfo.

    Adds a blank line, to separate the content from preceding text.
    """
    self.body.append("\n")


def register(app: Sphinx) -> None:
    """Register the vertex node, directive, and events."""
    app.add_node(
        VertexNode,
        html=(visit_node, depart_node),
        latex=(visit_node, depart_node),
        text=(visit_node, depart_node),
        man=(visit_node_man, depart_node),
        texinfo=(visit_node_texinfo, depart_node),
    )

    app.add_directive("vertex", Directive)

    events.register(app)
