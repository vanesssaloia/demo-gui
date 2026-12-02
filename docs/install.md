---
icon: lucide/arrow-big-down-dash
title: "Install"
tags:
    - python
    - pip
    - install
---

# Installation

!!! note "Requirements"

    This package requires a Python version **equal or higher than 3.11**.

From the root of the repository, install the package with ``pip``:

```bash title="install with pip"
pip install .
```

Optional dependencies are available for development, testing and documentation:

```bash title="install for development"
pip install -e ".[dev,test,docs]"
```

## Run the app

```bash
demo-gui
```

or, equivalently, `python -m demo_gui.main`.

## Run the tests

```bash
python -m pytest
```

A coverage report is printed on the terminal and saved in `htmlcov/`.

## Build the documentation

```bash
python -m zensical serve   # live preview on http://localhost:8000
python -m zensical build   # static site in ./site
```
