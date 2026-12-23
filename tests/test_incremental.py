"""Tests for incremental and parallel builds."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from sphinx_graph import vertex
from sphinx_graph.vertex.state import DuplicateIdError, GraphDomain

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from sphinx.testing.util import SphinxTestApp

    Build = Callable[..., SphinxTestApp]

TABLE = ".. vertex-table::\n"


def vertex_rst(uid: str, parents: str | None = None, text: str = "content") -> str:
    options = f"   :parents: {parents}\n" if parents else ""
    return f".. vertex:: {uid}\n{options}\n   {text}\n\n"


@pytest.fixture
def build(tmp_path: Path, make_app: Callable[..., SphinxTestApp]) -> Build:
    """Write (or delete, if None) the given pages, then build the project."""
    srcdir = tmp_path / "src"
    srcdir.mkdir()
    (srcdir / "conf.py").write_text('extensions = ["sphinx_graph"]\n')
    (srcdir / "index.rst").write_text(
        "Index\n=====\n\n.. toctree::\n   :glob:\n\n   d*\n"
    )

    def _build(
        pages: dict[str, str | None] | None = None, **kwargs: str | int
    ) -> SphinxTestApp:
        for name, content in (pages or {}).items():
            path = srcdir / f"{name}.rst"
            if content is None:
                path.unlink()
            else:
                path.write_text(f"{name}\n{'=' * len(name)}\n\n{content}")
        app = make_app(srcdir=srcdir, **kwargs)
        app.build()
        return app

    return _build


def html(app: SphinxTestApp, page: str) -> str:
    return (app.outdir / f"{page}.html").read_text(encoding="utf-8")


def table_docs(app: SphinxTestApp) -> set[str]:
    return GraphDomain.get(app.env).graph_data.table_docs


def test_edit_and_rebuild(build: Build) -> None:
    build({"d1": vertex_rst("A") + TABLE})
    app = build({"d1": vertex_rst("A", text="edited") + TABLE})

    assert "edited" in html(app, "d1")
    assert list(vertex.State.read(app.env).vertices) == ["A"]
    assert table_docs(app) == {"d1"}


def test_delete_page(build: Build) -> None:
    build({"d1": vertex_rst("A"), "d2": vertex_rst("B") + TABLE, "d3": TABLE})
    app = build({"d2": None})

    assert list(vertex.State.read(app.env).vertices) == ["A"]
    assert table_docs(app) == {"d3"}
    assert "#B" not in html(app, "d3")


@pytest.mark.parametrize("parallel", [0, 2])
@pytest.mark.parametrize(("source", "target"), [("d1", "d2"), ("d2", "d1")])
def test_move_vertex(build: Build, source: str, target: str, parallel: int) -> None:
    build({
        source: vertex_rst("A"),
        target: "empty",
        "d3": vertex_rst("B", "A"),
        "d4": TABLE,
    })
    app = build({source: "empty", target: vertex_rst("A")}, parallel=parallel)

    for page in ["d3", "d4"]:
        assert f'href="{target}.html#A"' in html(app, page)
        assert f'href="{source}.html#A"' not in html(app, page)


def test_child_links_are_updated(build: Build) -> None:
    app = build({"d1": vertex_rst("A"), "d2": "empty", "d3": TABLE})
    assert "#B" not in html(app, "d1")

    app = build({"d2": vertex_rst("B", "A")})
    assert 'href="d2.html#B"' in html(app, "d1")
    assert 'href="d2.html#B"' in html(app, "d3")

    app = build({"d2": "empty"})
    assert "#B" not in html(app, "d1")
    assert "#B" not in html(app, "d3")


def test_unaffected_pages_are_not_rewritten(build: Build) -> None:
    pages: dict[str, str | None] = {
        "d1": vertex_rst("A"),
        "d2": vertex_rst("B", "A"),
        "d3": vertex_rst("C"),
        "d4": TABLE,
    }
    app = build(pages)

    def mtimes() -> dict[str, int]:
        return {p: (app.outdir / f"{p}.html").stat().st_mtime_ns for p in pages}

    before = mtimes()

    def rewritten() -> set[str]:
        return {page for page, mtime in mtimes().items() if mtime > before[page]}

    build()
    assert rewritten() == set()

    build({"d2": vertex_rst("B", "A", text="edited")})
    assert rewritten() == {"d2", "d4"}


def test_table_order_matches_a_fresh_build(build: Build) -> None:
    build({"d1": vertex_rst("A"), "d2": vertex_rst("B"), "d3": TABLE})
    app = build({"d1": vertex_rst("A", text="edited")})

    assert list(vertex.State.read(app.env).vertices) == ["A", "B"]


def test_second_builder_reuses_environment(build: Build) -> None:
    build({"d1": vertex_rst("A"), "d2": vertex_rst("B", "A"), "d3": TABLE})
    app = build(buildername="text")

    assert "Children: B" in (app.outdir / "d1.txt").read_text(encoding="utf-8")
    assert "| A " in (app.outdir / "d3.txt").read_text(encoding="utf-8")


def test_warning_is_emitted_once(build: Build) -> None:
    pages: dict[str, str | None] = {f"d{i}": vertex_rst(f"V{i}") for i in range(5)}
    app = build(pages | {"d5": vertex_rst("V5", "V0:abcd")})

    assert app.warning.getvalue().count("suspect link found") == 1


def test_parallel_tables(build: Build) -> None:
    pages: dict[str, str | None] = {
        f"d{i}": vertex_rst(f"V{i}") + TABLE for i in range(6)
    }
    app = build(pages, parallel=2)

    assert table_docs(app) == set(pages)
    for page in pages:
        assert all(f"#V{i}" in html(app, page) for i in range(6))


@pytest.mark.parametrize("parallel", [0, 2])
def test_duplicate_ids_in_different_pages(build: Build, parallel: int) -> None:
    # The first and last pages are read by different workers. Had one worker read both,
    # this would raise a SphinxParallelError instead.
    pages: dict[str, str | None] = {f"d{i}": vertex_rst(f"V{i}") for i in range(5)}

    with pytest.raises(DuplicateIdError, match=r"^Vertex V0 already exists\.$"):
        build(pages | {"d5": vertex_rst("V0")}, parallel=parallel)


@pytest.mark.parametrize("parallel", [0, 2])
def test_duplicate_id_can_be_fixed(build: Build, parallel: int) -> None:
    uids = [f"V{i}" for i in range(6)]
    app = build(
        {f"d{i}": vertex_rst(uid) for i, uid in enumerate(uids)}, parallel=parallel
    )

    def rebuild(uids: list[str]) -> None:
        # use the same app, so that nothing is reset between builds, and change every
        # page, so that the first and last are read by different workers
        for i, uid in enumerate(uids):
            (app.srcdir / f"d{i}.rst").write_text(vertex_rst(uid, text="edited"))
        app.build()

    with pytest.raises(DuplicateIdError, match=r"^Vertex V0 already exists\.$"):
        rebuild([*uids[:-1], "V0"])

    rebuild(uids)
    assert list(vertex.State.read(app.env).vertices) == uids


def test_parallel_incremental_rebuild(build: Build) -> None:
    pages: dict[str, str | None] = {
        f"d{i}": vertex_rst(f"V{i}") + TABLE for i in range(8)
    }
    build(pages, parallel=2)
    edited: dict[str, str | None] = {
        f"d{i}": vertex_rst(f"V{i}", "V7", text="edited") + TABLE for i in range(4)
    }
    app = build(edited, parallel=2)

    assert list(vertex.State.read(app.env).vertices) == [f"V{i}" for i in range(8)]
    assert table_docs(app) == set(pages)
    assert all(f'href="d{i}.html#V{i}"' in html(app, "d7") for i in range(4))
