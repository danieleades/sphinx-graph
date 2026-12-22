import re
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from sphinx.testing.util import SphinxTestApp


@pytest.mark.sphinx("man", testroot="builders", freshenv=True, warningiserror=True)
def test_man(app: SphinxTestApp) -> None:
    app.build()
    output = (app.outdir / "builders.1").read_text(encoding="utf-8")

    # vertex content starts on a new line, separated from preceding text
    # (the markup which closes the header depends on the layout's styling)
    assert re.search(
        r"\| Tags: alpha, beta\S*\n\.sp\ncontent of the subtle vertex\n", output
    )
    assert (
        "\n.sp\ncontent of the transparent vertex"
        "\n.sp\ncontent of another transparent vertex\n"
    ) in output
    # roff requests are only recognised at the start of a line
    assert "\n.INDENT 0.0\n.IP \\(bu 2\nlist item in a subtle vertex\n" in output
    assert "\n.IP \\(bu 2\nlist item in a transparent vertex\n" in output

    table = output[output.index(".TS\n") : output.index(".TE\n")]
    assert "T{\nuid\nT}\tT{\ntags\nT}\tT{\nparents\nT}\tT{\nchildren\nT}\n" in table
    assert "T{\nalpha, beta\nT}" in table
    # the markup around references varies between docutils versions
    assert re.findall(r"\n_\nT{\n.*?USR\\-(\d+)", table) == [
        f"0{uid}" for uid in range(1, 6)
    ]


@pytest.mark.sphinx("texinfo", testroot="builders", freshenv=True, warningiserror=True)
def test_texinfo(app: SphinxTestApp) -> None:
    app.build()
    output = (app.outdir / "builders.texi").read_text(encoding="utf-8")

    # vertex content is separated from preceding text by a blank line
    assert re.search(
        r"\| Tags: alpha, beta\S*\n\ncontent of the subtle vertex\n", output
    )
    assert "\n\ncontent of the transparent vertex\n" in output
    assert "\n\ncontent of another transparent vertex\n" in output
    assert "@item \nlist item in a subtle vertex\n@end itemize\n" in output
    assert "@item \nlist item in a transparent vertex\n@end itemize\n" in output

    table = output[output.index("@multitable") : output.index("@end multitable")]
    # the column widths must leave room for the content
    assert table.splitlines()[0].split() == ["@multitable", *4 * [f"{{{'x' * 27}}}"]]
    [_, headers, *rows] = [
        [cell.strip() for cell in row.split("@tab")]
        for row in table.replace("@headitem", "@item").split("@item")
    ]
    assert headers == ["uid", "tags", "parents", "children"]
    assert [row[0].partition(",,")[2] for row in rows] == [
        f"USR-0{uid}}}" for uid in range(1, 6)
    ]
    assert rows[0][1] == "alpha, beta"
    assert "USR-01" in rows[1][2]
    assert "USR-04" in rows[1][3]


@pytest.mark.sphinx("text", testroot="builders", freshenv=True, warningiserror=True)
def test_text_table(app: SphinxTestApp) -> None:
    app.build()
    output = (app.outdir / "index.txt").read_text(encoding="utf-8")

    rows = [line.split() for line in output.splitlines() if line.startswith("| ")]
    assert rows[0] == ["|", "uid", "|", "tags", "|", "parents", "|", "children", "|"]
    assert rows[1][:6] == ["|", "USR-01", "|", "alpha,", "beta", "|"]
