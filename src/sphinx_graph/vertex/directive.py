"""Sphinx Directive for Vertex objects."""

from __future__ import annotations

import base64
import hashlib
from typing import TYPE_CHECKING, ClassVar

from docutils import nodes
from sphinx.errors import SphinxError
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import nested_parse_with_titles

from sphinx_graph import parse
from sphinx_graph.vertex import state
from sphinx_graph.vertex.config import Config as VertexConfig
from sphinx_graph.vertex.info import Info
from sphinx_graph.vertex.node import VertexNode

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sphinx.util.typing import OptionSpec

    from sphinx_graph.config import Config

logger = logging.getLogger(__name__)

__all__ = [
    "Directive",
]


class Directive(SphinxDirective):
    """An RST node representing a To-Do item."""

    has_content = True
    required_arguments = 1
    option_spec: ClassVar[OptionSpec] = {
        "parents": parse.parents,
        "layout": parse.string,
        "require_fingerprints": parse.boolean,
        "type": parse.string,
        "tags": parse.comma_separated_list,
        "require_parents": parse.boolean,
    }

    def run(self) -> Sequence[nodes.Node]:
        """Run the directive and return a Vertex node."""
        uid = self.arguments[0]
        parents = self.options.get("parents", {})
        content_node = VertexNode(graph_uid=uid)
        nested_parse_with_titles(self.state, self.content, content_node)

        fingerprint = base64.b64encode(
            hashlib.md5(content_node.astext().encode()).digest(),  # ruff: ignore[hashlib-insecure-hash-function]
        )[:4].decode()

        vertex_config = self.vertex_config()
        if vertex_config.regex and not vertex_config.regex.match(uid):
            msg = (
                f"vertex '{uid}' doesn't satisfy the configured regex"
                f" ('{vertex_config.regex.pattern}')"
            )
            logger.error(
                msg,
                location=(self.env.docname, self.lineno),
            )
            raise SphinxError(msg)

        if vertex_config.require_parent and len(parents) < 1:
            msg = f"vertex '{uid}' is required to have at least one parent but has none"
            logger.error(
                msg,
                location=(self.env.docname, self.lineno),
            )
            raise SphinxError(msg)

        state.insert_vertex(
            self.env,
            uid,
            Info(
                docname=self.env.docname,
                config=vertex_config,
                parents=parents,
                fingerprint=fingerprint,
                tags=self.options.get("tags", []),
            ),
        )

        targetnode = nodes.target("", "", ids=[uid])

        return [targetnode, content_node]

    def _default_config(self) -> VertexConfig:
        """The global default vertex configuration."""
        config: Config = self.env.app.config.graph_config
        return config.vertex_config

    def _directive_config(self) -> VertexConfig:
        """The configuration set on this specific directive."""
        return VertexConfig(
            require_fingerprints=self.options.get("require_fingerprints"),
            require_parent=self.options.get("require_parents"),
            layout=self.options.get("layout"),
        )

    def _type_config(self) -> VertexConfig:
        """The configuration set for this 'type' of vertex.

        Returns a default configuration if not set

        Raises:
            SphinxError: If the type isn't configured.
        """
        config: Config = self.env.app.config.graph_config
        vertex_type = self.options.get("type")
        if not vertex_type:
            return VertexConfig()
        if vertex_type not in config.types:
            configured = ", ".join(f"'{name}'" for name in config.types) or "none"
            msg = (
                f"vertex '{self.arguments[0]}' has unknown type '{vertex_type}'"
                f" (configured types: {configured})"
            )
            logger.error(
                msg,
                location=(self.env.docname, self.lineno),
            )
            raise SphinxError(msg)
        return config.types[vertex_type]

    def vertex_config(self) -> VertexConfig:
        """The vertex configuration found by combining configuration sources.

        Configuration is combined in order of precedence (lowest to highest):

        1. default configuration (globally configured)
        2. 'type' configuration (set by vertex type)
        3. directive configuration (local config set on the directive)
        """
        return (
            self
            ._default_config()
            .override(self._type_config())
            .override(self._directive_config())
        )
