# Contributing to PyMuPDF

Thank you for your interest in contributing to **PyMuPDF**! PyMuPDF provides
high-performance Python bindings for the [MuPDF](https://mupdf.com/) library,
supporting PDF, XPS, EPUB, images, and Office documents (via optional extras).
Every contribution — from bug reports and documentation improvements to bug
fixes and new features — helps make the project better.

This guide explains how to report issues, set up a local development
environment, build PyMuPDF from source, run the test suite, build the
documentation, and submit pull requests.

---

## Table of Contents

1. [Community Guidelines](#community-guidelines)
2. [Getting Help](#getting-help)
3. [Reporting Bugs](#reporting-bugs)
4. [Suggesting Enhancements](#suggesting-enhancements)
5. [Repository Structure](#repository-structure)
6. [Development Setup](#development-setup)
7. [Building from Source](#building-from-source)
8. [Running Tests](#running-tests)
9. [Coding Style](#coding-style)
10. [Commit Messages](#commit-messages)
11. [Pull Request Process](#pull-request-process)
12. [Documentation](#documentation)
13. [Release Process](#release-process)
14. [License and CLA](#license-and-cla)

---

## Community Guidelines

Please be respectful and constructive in issues, pull requests, and community
channels. Maintainers reserve the right to close or remove contributions that
are abusive, off-topic, or otherwise inappropriate.

## Getting Help

Before opening an issue, please:

* Search the [existing issues](https://github.com/pymupdf/PyMuPDF/issues) for
  similar reports.
* Read the [official documentation](https://pymupdf.readthedocs.io/).
* Test with the latest release (`pip install --upgrade pymupdf`) or the `main`
  branch — your issue may already be resolved.

For general usage questions, you can also reach the community on the
[Artifex Discord](https://artifex.com/discord/artifex) or the
[MuPDF Forum](https://forum.mupdf.com/c/general/4).

## Reporting Bugs

Please use the [Bug Report template](./.github/ISSUE_TEMPLATE/bug_report.yml)
when opening an issue and include:

* A clear, concise description of the problem.
* Exact steps to reproduce it, ideally as a minimal self-contained Python
  snippet, along with any sample input files (when legally shareable).
* Observed behaviour versus expected behaviour.
* For build or installation failures, the **exact** commands run and their
  **complete** output.
* Environment details: operating system, Python version, PyMuPDF version
  (`pymupdf.pymupdf_version`), and MuPDF version (`pymupdf.mupdf_version` or
  `pymupdf.version`), or the output of `pymupdf-config`.

## Suggesting Enhancements

Feature requests are welcome via the
[Feature Request template](./.github/ISSUE_TEMPLATE/feature_request.md). Please
describe the problem or use case first, followed by the proposed behaviour or
API and any alternatives considered. Please open an issue for discussion before
submitting large pull requests.

---

## Repository Structure

* `src/` — Core PyMuPDF Python implementation (`__init__.py`, `utils.py`,
  `table.py`, `__main__.py`, etc.) and SWIG interface (`extra.i`).
* `src_classic/` — Legacy classic bindings kept for reference/compatibility.
* `tests/` — `pytest` test suite (`test_*.py`), test runner helpers
  (`conftest.py`, `run_compound.py`), and sample resources (`tests/resources/`).
* `docs/` — Sphinx reStructuredText (`.rst`) documentation source, theme assets,
  and sample scripts.
* `scripts/` — Developer and CI scripts (`test.py`, `sysinstall.py`,
  `gh_release.py`, `autovenv.py`).
* `setup.py` & `pyproject.toml` — PEP-517 build backend powered by `pipcl`.
* `changes.txt` — Release changelog.

## Development Setup

PyMuPDF requires **Python 3.11 or newer**. The Python bindings live in `src/`,
while the required MuPDF C/C++ source release is downloaded and compiled
automatically at build time unless overridden.

```bash
# 1. Clone your fork
git clone https://github.com/<your-username>/PyMuPDF.git
cd PyMuPDF

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .\.venv\Scripts\activate

# 3. Upgrade pip and install the build backend dependency
python -m pip install --upgrade pip wheel pipcl
```

### Platform prerequisites

* **Linux** — A C/C++ toolchain (`build-essential`), `python3-dev`, `swig`, and
  `git`. On Debian/Ubuntu:

  ```bash
  sudo apt-get install -y build-essential python3-dev swig git
  ```

* **macOS** — Xcode Command Line Tools (`xcode-select --install`) and `swig`
  (installed automatically via pip during wheel builds, or via Homebrew with
  `brew install swig`).

* **Windows** — Visual Studio 2019 or later with the *Desktop development with
  C++* workload, Python from [python.org](https://www.python.org/downloads/),
  and `git`.

## Building from Source

The build is driven by `setup.py` (via `pipcl` as the PEP-517 backend in
`pyproject.toml`). Note that editable installs (`pip install -e .`) are not
supported; install or build a wheel from the repository directory instead:

```bash
# Build MuPDF and install PyMuPDF into the active virtual environment
python -m pip install .

# Or build a wheel into wheelhouse/
python -m pip wheel . -w wheelhouse/
```

> **Note (`pymupdf` vs `pymupdf-lite`):** By default, building from this
> repository alone produces `pymupdf-lite` (core PyMuPDF without embedded
> `pymupdf-layout` and `pymupdf4llm`). To build the full `pymupdf` package, set
> both `PYMUPDF_SETUP_PATH_LAYOUT` and `PYMUPDF_SETUP_PATH_4LLM` to the
> **absolute paths** of local checkouts of those repositories; see
> `docs/installation.rst` and `setup.py` for details.

Common build environment variables (see the `setup.py` module docstring for the
complete list):

| Variable | Purpose |
| --- | --- |
| `PYMUPDF_SETUP_MUPDF_BUILD` | Override MuPDF source location: absolute path to a local MuPDF checkout, `git:--branch <branch> <url>`, or `""` to build against system MuPDF. |
| `PYMUPDF_SETUP_MUPDF_BUILD_TYPE` | Set extension/MuPDF build type: `release` (default), `debug`, `debugo`, or `memento`. |
| `PYMUPDF_SETUP_MUPDF_REBUILD` | Set to `0` to skip rebuilding MuPDF when iterating on PyMuPDF changes. |
| `PYMUPDF_SETUP_PY_LIMITED_API` | Set to `0` to disable Python Stable ABI (`abi3`) wheel builds (enabled by default). |
| `PYMUPDF_SETUP_PATH_LAYOUT` | Absolute path to a local `pymupdf_layout` checkout when building the full `pymupdf` wheel. |
| `PYMUPDF_SETUP_PATH_4LLM` | Absolute path to a local `pymupdf4llm` checkout when building the full `pymupdf` wheel. |
| `PYMUPDF_SETUP_SWIG` | Path or command to use instead of the default `swig` executable. |

## Running Tests

PyMuPDF provides a developer build-and-test runner at `scripts/test.py` as well
as standard `pytest` execution (configured in `pytest.ini` and `tests/conftest.py`).

### Using `scripts/test.py`

`scripts/test.py` automatically creates or reuses a virtual environment, builds
and installs PyMuPDF, installs test dependencies, and runs `pytest`:

```bash
# Build PyMuPDF (with default MuPDF download) and run the full test suite
python scripts/test.py build test

# Reuse the existing venv (-v 1) and run a single test by keyword
python scripts/test.py -v 1 test -k test_2548

# Reuse the existing venv (-v 1) and run a specific test file or function
python scripts/test.py -v 1 test -t tests/test_general.py

# Build and test against a local MuPDF checkout in debug mode
python scripts/test.py -m ../mupdf -d build test
```

Run `python scripts/test.py --help` to see all supported parameters and commands.

### Running `pytest` directly

Inside a virtual environment where PyMuPDF is already installed (`tests/conftest.py`
automatically installs required test packages such as `fontTools`,
`pymupdf-fonts`, `pillow`, `psutil`, `flake8`, `pylint`, and `codespell` unless
`PYMUPDF_SYSINSTALL_ROOT=-` is set):

```bash
python -m pip install pytest

# When testing a default local pymupdf-lite build (without layout/4llm):
PYMUPDF_TEST_USE_LAYOUT=0 PYMUPDF_TEST_USE_4LLM=0 pytest tests
```

Useful testing notes (see `tests/README.md` and `tests/conftest.py`):

* `scripts/test.py` sets `PYMUPDF_TEST_USE_LAYOUT=0` and `PYMUPDF_TEST_USE_4LLM=0`
  automatically; omit them only when testing a full `pymupdf` build that embeds
  both `pymupdf-layout` and `pymupdf4llm`.
* `tests/conftest.py` wraps every test to verify that `pymupdf.TOOLS.mupdf_warnings()`
  is empty and that global state is preserved.
* Set `PYMUPDF_PYTEST_RESUME=<test_function_name>` to skip earlier tests and
  resume at a specific test function.
* If built against a non-default/system MuPDF without PyMuPDF's custom config,
  `test_textbox3` may fail and can be skipped with `-k "not test_textbox3"`.

### Continuous Integration

GitHub Actions workflows live in `.github/workflows/`:

* `test_quick.yml` — Runs automatically on pull requests targeting `main`.
* `cla.yml` — Verifies that all pull request authors have signed the CLA.
* `test.yml`, `test_multiple.yml`, `test_sysinstall.yml`, `test_pyodide.yml`,
  and `test-valgrind.yml` — Cover multi-platform builds (`ubuntu-latest`,
  `windows-2022`, `macos-15`, `macos-15-intel`), multiple MuPDF branches,
  system installs, Pyodide, and Valgrind memory checks.

---

## Coding Style

* **Python** — Match the surrounding style in the file you are editing. Do not
  run whole-file reformatters on existing files, as that introduces unrelated
  churn. Code hygiene and spelling are checked by three test modules:
  * `tests/test_flake8.py` — Runs `flake8` (with the project's configured ignore
    list) over core modules in `src/`.
  * `tests/test_pylint.py` — Runs `pylint` across all `src/*.py` modules (if you
    add a new `src/*.py` file, also add its filename to `leafs` in
    `tests/test_pylint.py`).
  * `tests/test_codespell.py` — Runs `codespell` across tracked repository files
    on Unix.

  Verify lint and spellcheck compliance with:

  ```bash
  PYMUPDF_TEST_USE_LAYOUT=0 PYMUPDF_TEST_USE_4LLM=0 pytest tests/test_flake8.py tests/test_pylint.py tests/test_codespell.py
  ```

* **C / C++ / SWIG** — Follow the conventions in `src/extra.i` and MuPDF (4-space
  or tab indentation matching surrounding code, clear error handling).
* **Docstrings** — Public classes, methods, and functions use reStructuredText
  (RST) docstrings so Sphinx renders them cleanly on Read the Docs.

## Commit Messages

Write clear, focused commit messages matching the repository's history:

```text
<component or scope>: <concise summary>

<optional body explaining the motivation, root cause, and approach>
```

Examples from recent history:

* `Fix #5344: insert_pdf() no longer empties the source's /AcroForm/Fields.`
* `tests/test_tables.py: test_5327(): new, for #5327.`
* `setup.py: Use mupdf-1.28.7 by default.`
* `Docs: Fixes build warnings - tightens up many attribute & method refs`

## Pull Request Process

1. **Fork** the repository and create a branch from `main`:
   ```bash
   git checkout -b fix/short-description
   ```
2. **Keep changes focused.** Each pull request should address a single bug,
   feature, or documentation improvement without unrelated formatting diffs.
3. **Add or update tests and documentation** alongside behaviour or API changes
   (typically adding a `test_<issue>()` function in the relevant `tests/test_*.py`
   module or a new `tests/test_<issue>.py` file).
4. **Run relevant tests locally** (including `tests/test_flake8.py`,
   `tests/test_pylint.py`, and `tests/test_codespell.py`) before pushing.
5. **Open a pull request** against `pymupdf:main` describing:
   * What changed and why.
   * How the change was tested.
   * Any linked issues (for example, `Fixes #1234`).
6. **Sign the CLA.** On your first pull request, **CLA Assistant** will post a
   comment with instructions to read and sign the Artifex Contributor License
   Agreement.
7. **Address review feedback** by pushing follow-up commits or rebasing cleanly
   as requested by maintainers.

## Documentation

* Documentation is built with Sphinx from reStructuredText (`.rst`) files in
  `docs/` and published at <https://pymupdf.readthedocs.io/> (configured via
  `.readthedocs.yaml`).
* To build the HTML documentation locally (see `docs/README.md` for details and
  formatting conventions such as double backticks `` ``obj`` `` and `|PyMuPDF|`):

  ```bash
  python -m pip install -r docs/requirements.txt
  cd docs
  sphinx-build -b html . build/html
  ```

  For live reload while editing documentation:

  ```bash
  python -m pip install sphinx-autobuild
  cd docs
  sphinx-autobuild . _build/html
  ```

* Public API additions or user-visible fixes should update the corresponding
  files under `docs/` (and `changes.txt` when requested by maintainers).

## Release Process

Releases are cut from `main` by Artifex maintainers using `scripts/gh_release.py`
and `cibuildwheel` to build and test wheels across supported platforms before
publishing to PyPI and updating `changes.txt`. Contributors do not need to edit
version numbers or release scripts in regular pull requests.

## License and CLA

PyMuPDF is dual-licensed under the **GNU Affero General Public License v3.0**
(see [`COPYING`](./COPYING)) and commercial licenses available from
[Artifex Software, Inc.](https://artifex.com/licensing/).

All contributors must sign the
[Artifex Contributor License Agreement (CLA)](https://artifex.com/documents/Artifex%20Contributor%20License%20Agreement.pdf),
which is verified automatically on pull requests by CLA Assistant. If your
employer may hold rights to your contributions, please ensure you have
permission before signing and submitting a pull request.
