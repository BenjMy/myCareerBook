# My career book

The source of https://benjmy.github.io/myCareerBook, built with [Jupyter Book](https://jupyterbook.org).

## Add a contribution

The CV lists come from the entries in `data/`, one file per section (`publications.yaml`, `talks.yaml`, `projects.yaml` and so on). The CV generator in CV_BM reads the same files, so an entry added once shows up in both the website and the CV.

1. Add the entry in `data/`, by hand or with the tools in CV_BM (paper search, form or Excel file).
2. Commit and push to `main`. The website is rebuilt and published automatically.

Texts, figures and project descriptions are still edited in the `.md` pages.

## Preview the website on your computer

You need Python with PyYAML, and Node.js 22 or later.

    pip install pyyaml
    npm install -g jupyter-book
    python make_pages.py
    jupyter-book start

`make_pages.py` writes the lists to `CV/generated/`, and the pages include them. Run it again after each change in `data/`. Don't edit or commit the generated files.

A pull request also builds the website, to check it before anything is published.
