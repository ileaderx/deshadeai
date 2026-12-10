r"""Write paper/submission/: the files to upload to the journal.

The Springer Nature template asks for "one .tex document" ("Please do not use \input{...} to
include other tex files") and for the images "on the same level as your LaTeX document", not in
subfolders. This script copies paper/manuscript.tex with every \input{generated/...} inlined and
the figure paths flattened, next to the figures it uses, the class and bibliography style files
and references.bib. It then compiles the folder from scratch (pdflatex, bibtex, pdflatex x2) and
stops with an error if LaTeX reports an error or an undefined reference or citation. The build
products are deleted afterwards, except manuscript.bbl (the typeset reference list, for a
submission system that does not run BibTeX), so the folder holds only what is uploaded: as a
.zip file on the Springer Nature submission site.

    python scripts/make_submission.py

Run scripts/make_paper_assets.py first (it renders figures/architecture.pdf).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

PAPER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper")
OUT = os.path.join(PAPER, "submission")
SUPPORT = ["sn-jnl.cls", "sn-mathphys-num.bst", "references.bib"]
LATEX = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "manuscript.tex"]


def inline_inputs(text: str) -> str:
    def repl(m):
        path = os.path.join(PAPER, m.group(1) + ("" if m.group(1).endswith(".tex") else ".tex"))
        with open(path) as fh:
            return inline_inputs(fh.read()).rstrip("\n")

    return re.sub(r"\\input\{(generated/[^}]+)\}", repl, text)


def flatten(tex: str) -> tuple[str, list[str]]:
    tex = inline_inputs(tex)
    if "\\input{" in tex:
        sys.exit("make_submission: an \\input other than generated/ is left in manuscript.tex")
    tex = tex.replace("\\graphicspath{{figures/}}\n\n", "").replace("\\graphicspath{{figures/}}\n", "")
    figures = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex)
    for name in figures:
        if "/" in name:
            sys.exit(f"make_submission: figure '{name}' is in a subfolder; name it without a path")
    header = ("%% Single-file version of paper/manuscript.tex, written by scripts/make_submission.py:\n"
              "%% edit the master file and run the script again instead of editing this one.\n")
    return header + tex, figures


def run(cmd: list[str]) -> str:
    r = subprocess.run(cmd, cwd=OUT, capture_output=True, text=True, errors="replace", check=False)
    if r.returncode:
        sys.exit(f"make_submission: {' '.join(cmd)} failed\n{r.stdout[-3000:]}")
    return r.stdout


def main():
    with open(os.path.join(PAPER, "manuscript.tex")) as fh:
        tex, figures = flatten(fh.read())
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    with open(os.path.join(OUT, "manuscript.tex"), "w") as fh:
        fh.write(tex)
    for name in figures:
        src = os.path.join(PAPER, "figures", name)
        if not os.path.isfile(src):
            sys.exit(f"make_submission: figures/{name} does not exist (run scripts/make_paper_assets.py)")
        shutil.copyfile(src, os.path.join(OUT, name))
    for name in SUPPORT:
        shutil.copyfile(os.path.join(PAPER, name), os.path.join(OUT, name))

    # The check: the folder compiles on its own, like on the journal's submission system.
    run(LATEX)
    run(["bibtex", "manuscript"])
    run(LATEX)
    run(LATEX)
    with open(os.path.join(OUT, "manuscript.log"), errors="replace") as fh:
        log = fh.read()
    problems = [line for line in log.splitlines()
                if re.search(r"undefined|Rerun to get|^! ", line) and "Font shape" not in line]
    if problems:
        sys.exit("make_submission: the single-file version does not build cleanly:\n" + "\n".join(problems))
    pages = re.search(r"Output written on manuscript\.pdf \((\d+) pages", log)
    for name in os.listdir(OUT):
        if name.startswith("manuscript.") and name not in ("manuscript.tex", "manuscript.bbl"):
            os.remove(os.path.join(OUT, name))
    files = sorted(os.listdir(OUT))
    print(f"wrote paper/submission/ ({len(files)} files; compiles to {pages.group(1) if pages else '?'} pages):")
    for name in files:
        print("  ", name)


if __name__ == "__main__":
    main()
