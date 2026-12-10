"""Build paper/manuscript.docx from paper/manuscript.tex with pandoc.

Some journals ask for a Word file, and co-authors often edit in Word. The LaTeX source
remains the master copy: this script makes a pandoc-friendly copy of it (generated
tables and numbers inlined, the PDF figures replaced by PNG images, and the title block
and back matter of the Springer Nature class rewritten as plain text) and converts that
copy with pandoc, numbering the references in IEEE style (paper/ieee.csl).

    python scripts/make_docx.py

Requires pandoc >= 2.11, and pdftoppm for the architecture figure. Run
scripts/make_paper_assets.py first.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import zipfile

PAPER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper")

def architecture_png(tmp: str) -> str:
    """The architecture figure (figures/architecture.pdf) as a PNG with a white margin."""
    from PIL import Image, ImageOps

    subprocess.run(["pdftoppm", "-r", "250", "-png", "-singlefile", os.path.join(PAPER, "figures", "architecture.pdf"),
                    os.path.join(tmp, "arch")], check=True)
    im = Image.open(os.path.join(tmp, "arch.png")).convert("RGB")
    im = ImageOps.expand(im.crop(ImageOps.invert(im).getbbox()), border=12, fill=(255, 255, 255))
    out = os.path.join(tmp, "architecture.png")
    im.save(out)
    return out


def reference_docx(tmp: str) -> str:
    """pandoc's default Word styles with smaller table text and upright captions."""
    data = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True,
                          check=True).stdout
    src, out = os.path.join(tmp, "default.docx"), os.path.join(tmp, "reference.docx")
    with open(src, "wb") as fh:
        fh.write(data)
    small = '<w:rPr><w:sz w:val="17" /><w:szCs w:val="17" /></w:rPr>'
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            buf = zin.read(item.filename)
            if item.filename == "word/styles.xml":
                xml = buf.decode("utf-8")
                # table cells (style "Compact"): 8.5 pt
                xml = re.sub(r'(<w:style [^>]*w:styleId="Compact">.*?</w:pPr>)', lambda m: m.group(1) + small, xml,
                             count=1, flags=re.DOTALL)
                # captions: upright, 9.5 pt
                xml = re.sub(r'(<w:style [^>]*w:styleId="Caption">.*?)<w:rPr>\s*<w:i />\s*</w:rPr>',
                             lambda m: m.group(1) + '<w:rPr><w:sz w:val="19" /><w:szCs w:val="19" /></w:rPr>', xml,
                             count=1, flags=re.DOTALL)
                buf = xml.encode("utf-8")
            zout.writestr(item, buf)
    return out


def plain_alt_text(text: str) -> str:
    """TeX math in a table's alternative text (which pandoc copies from the caption) as plain text."""
    text = text.replace(r"F^{\max}_\beta", "Fβmax").replace(r"F^w_\beta", "Fβw")
    text = text.replace(r"\times", "×").replace(r"\beta", "β").replace(r"\max", "max")
    return re.sub(r"[{}^_]", "", text)


def widen_tables(path: str) -> None:
    """Let every table span the text width (pandoc writes auto-width tables) and give it
    plain alternative text."""
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            buf = zin.read(item.filename)
            if item.filename == "word/document.xml":
                buf = buf.replace(b'<w:tblW w:type="auto" w:w="0" />', b'<w:tblW w:type="pct" w:w="5000" />')
                buf = re.sub(r'(<w:tblCaption w:val=")([^"]*)"', lambda m: m.group(1) + plain_alt_text(m.group(2)) + '"',
                             buf.decode("utf-8")).encode("utf-8")
            zout.writestr(item, buf)
    os.replace(tmp, path)


def inline_inputs(text: str) -> str:
    def repl(m):
        name = m.group(1)
        if name.startswith("figures/"):
            return m.group(0)
        path = os.path.join(PAPER, name if name.endswith(".tex") else name + ".tex")
        with open(path) as fh:
            return inline_inputs(fh.read())

    return re.sub(r"\\input\{([^}]+)\}", repl, text)


def number_equations(tex: str) -> str:
    """Numbered equations become display math with a visible number; \\eqref and \\ref follow."""
    labels = {}

    def eq(m):
        body = m.group(1)
        n = len(labels) + 1
        lab = re.search(r"\\label\{([^}]+)\}", body)
        labels[lab.group(1) if lab else f"_eq{n}"] = n
        body = re.sub(r"\\label\{[^}]+\}", "", body).strip()
        return f"\\[\n{body} \\qquad ({n})\n\\]"

    tex = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", eq, tex, flags=re.DOTALL)
    for lab, n in labels.items():
        tex = tex.replace(f"\\eqref{{{lab}}}", f"({n})").replace(f"\\ref{{{lab}}}", str(n))
    return tex


def number_captions(tex: str) -> str:
    """Prefix figure and table captions with their number (pandoc's Word writer does not)."""
    count = {"figure": 0, "table": 0}

    def env(m):
        kind = m.group(1)
        count[kind] += 1
        name = "Figure" if kind == "figure" else "Table"
        return m.group(0).replace("\\caption{", f"\\caption{{\\textbf{{{name} {count[kind]}.}} ", 1)

    return re.sub(r"\\begin\{(figure|table)\}.*?\\end\{\1\}", env, tex, flags=re.DOTALL)


def braced(text: str, i: int) -> tuple[str, int]:
    """The contents of the brace group that opens at text[i], and the index after it."""
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{" and text[j - 1] != "\\":
            depth += 1
        elif text[j] == "}" and text[j - 1] != "\\":
            depth -= 1
            if depth == 0:
                return text[i + 1:j], j + 1
    raise ValueError(f"unbalanced braces after {text[i:i + 40]!r}")


def command(text: str, name: str, start: int = 0) -> tuple[int, int, str] | None:
    """(start, end, argument) of the first \\name, \\name* or \\name[...] with a braced argument."""
    m = re.compile(r"\\" + name + r"\*?(?:\[[^\]]*\])?(?=\{)").search(text, start)
    if not m:
        return None
    arg, end = braced(text, m.end())
    return m.start(), end, arg


def title_block(tex: str) -> str:
    r"""The title, authors, affiliation, abstract and keywords of the Springer Nature class
    (\title[short]{...}, \author*[1]{\fnm{}\sur{}}, \email, \affil*[1]{\orgdiv...}, \abstract{},
    \keywords{}) as a plain title, a list of authors and paragraphs under \maketitle."""
    # the \corrorcid definition: pandoc would expand it into internals of the class
    tex = re.sub(r"\\makeatletter\n.*?\\makeatother\n", "", tex, flags=re.DOTALL)
    s, e, title = command(tex, "title")
    tex = tex[:s] + "\\title{" + title + "}" + tex[e:]

    authors, corr, start, block_start = [], None, 0, None
    while (c := command(tex, "author", start)):
        s, e, arg = c
        first, last = re.search(r"\\fnm\{([^}]*)\}\s*\\sur\{([^}]*)\}", arg).groups()
        star = tex[s:s + 8] == "\\author*"
        affils = re.match(r"\\author\*?\[([^\]]*)\]", tex[s:]).group(1)
        authors.append(f"{first} {last}\\textsuperscript{{{affils}{',*' if star else ''}}}")
        if star:
            corr = tex[e:tex.index("\n", e)]
        if block_start is None:
            block_start = s
        start = e
    email = re.search(r"\\email\{([^}]*)\}", corr).group(1)
    orcid = re.search(r"\\corrorcid\{([^}]*)\}", corr)

    lines, block_end = [], start
    while (c := command(tex, "affil", block_end)):
        s, block_end, arg = c
        num = re.match(r"\\affil\*?\[([^\]]*)\]", tex[s:]).group(1)
        part = {k: (m.group(1) if (m := re.search(r"\\" + k + r"\{([^}]*)\}", arg)) else "")
                for k in ("orgdiv", "orgname", "city", "postcode", "state", "country")}
        place = " ".join(x for x in (part["city"], part["postcode"]) if x)
        addr = ", ".join(x for x in (part["orgdiv"], part["orgname"], place, part["state"], part["country"]) if x)
        lines.append(f"\\textsuperscript{{{num}}}{addr}")
    contact = f"E-mail: \\href{{mailto:{email}}}{{{email}}}"
    if orcid:
        contact += f"; ORCID: \\href{{https://orcid.org/{orcid.group(1)}}}{{{orcid.group(1)}}}"
    lines.append(f"\\textsuperscript{{*}}Corresponding author. {contact}")
    tex = tex[:block_start] + "\\author{" + " \\and ".join(authors) + "}" + tex[block_end:]

    front = "\\\\\n".join(lines) + "\n\n"
    for name, heading in (("abstract", "\\section*{Abstract}\n"), ("keywords", "\\noindent\\textbf{Keywords:} ")):
        s, e, arg = command(tex, name)
        tex = tex[:s] + tex[e:]
        front += heading + arg + "\n\n"
    return tex.replace("\\maketitle\n", "\\maketitle\n\n" + front, 1)


def figure_path(m: re.Match, arch_png: str) -> str:
    r"""\includegraphics of a figure in figures/: the PDF figures as their PNG versions."""
    name = m.group(2)
    if name == "architecture.pdf":
        path = arch_png
    else:
        path = "figures/" + (name[:-4] + ".png" if name.endswith(".pdf") else name)
        if not os.path.exists(os.path.join(PAPER, path)):
            sys.exit(f"missing {path}: run scripts/make_paper_assets.py first")
    return rf"\includegraphics{m.group(1) or ''}{{{path}}}"


def pandoc_source(arch_png: str) -> str:
    with open(os.path.join(PAPER, "manuscript.tex")) as fh:
        tex = fh.read()
    tex = inline_inputs(tex)
    tex = title_block(tex)
    tex = tex.replace("\\graphicspath{{figures/}}\n", "")
    tex = re.sub(r"\\includegraphics(\[[^\]]*\])?\{([^}/]+)\}", lambda m: figure_path(m, arch_png), tex)
    tex = tex.replace(r"\providecommand", r"\newcommand")
    tex = number_equations(tex)
    tex = number_captions(tex)
    tex = tex.replace("\\paragraph{", "\\paragraph*{")  # run-in headings stay unnumbered
    # back matter: the class's run-in headings (\bmhead{Funding}) as bold text
    tex = tex.replace("\\backmatter\n", "")
    tex = re.sub(r"\\bmhead\{([^}]*)\}\s*", r"\\noindent\\textbf{\1.} ", tex)
    tex = re.sub(r"\\cmidrule(\([^)]*\))?\{[^}]*\}", "", tex)  # pandoc copies these into the first cell
    # superscripts written as math with an empty base render badly in Word
    return tex.replace("U$^2$", "U\\textsuperscript{2}").replace("$^\\dagger$", "\\textsuperscript{\u2020}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        arch = architecture_png(tmp)
        src = os.path.join(tmp, "manuscript_pandoc.tex")
        with open(src, "w") as fh:
            fh.write(pandoc_source(arch))
        bib = os.path.join(tmp, "references.bib")
        with open(os.path.join(PAPER, "references.bib")) as fh, open(bib, "w") as out_bib:
            out_bib.write(fh.read().replace("U$^2$", "U\\textsuperscript{2}"))
        out = os.path.join(PAPER, "manuscript.docx")
        cmd = ["pandoc", src, "-f", "latex", "-t", "docx", "-o", out, "--citeproc", "--number-sections",
               "--reference-doc", reference_docx(tmp),
               "--bibliography", bib, "--csl", os.path.join(PAPER, "ieee.csl"),
               f"--resource-path={PAPER}"]
        r = subprocess.run(cmd, cwd=PAPER, capture_output=True, text=True, check=False)
        if r.returncode:
            sys.exit(r.stderr)
        widen_tables(out)
        for line in r.stderr.splitlines():
            print("pandoc:", line)
        print(f"wrote {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
