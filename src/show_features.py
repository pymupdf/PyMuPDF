import hashlib
import importlib.metadata
import json
import os
import pathlib
import subprocess
import sys
import textwrap

import platformdirs
import pymupdf

# Initial check of installed PyMuPDF components
pymupdf_versions = {}
pymupdf_products = (
    "pymupdf",
    "pymupdf_lite",
    "pymupdf_layout",
    "pymupdf4llm",
    "pymupdf_charts",
)
for product in pymupdf_products:
    PYFULL = False
    PYLITE = False
    try:
        rc = importlib.metadata.version(product)
        pymupdf_versions[product] = rc
        if product == "pymupdf":
            PYFULL = True
        elif product == "pymupdf_lite":
            PYLITE = True
    except importlib.metadata.PackageNotFoundError:
        pymupdf_versions[product] = None
        if product == "pymupdf":
            PYFULL = False
        elif product == "pymupdf_lite":
            PYLITE = False

# Collection of recipes for handling installation conflicts and issues
recipe1 = """Error: Both, pymupdf and pymupdf-lite are installed.
This will lead to conflicts or unexpected behavior. Please
uninstall both versions and reinstall the desired one. Run:
|`pip uninstall pymupdf-lite pymupdf pymupdf4llm pymupdf-layout`.
|Then install the desired version of PyMuPDF using repair parameters of pip.
For example install the full version of PyMuPDF via
|`pip install --force-reinstall --no-cache-dir pymupdf`."""

recipe2 = f"""Error: pymupdf-lite is installed together with pymupdf4llm or
pymupdf-layout. This will lead to conflicts or unexpected behavior.
Please uninstall pymudf4llm, respectively pymupdf-layout, before proceeding.
||Installation data:|{'|'.join(f"{k} == {v}" for k, v in pymupdf_versions.items() if k != 'pymupdf')}"""

recipe3 = f"""Error: the full version of PyMuPDF is installed, but not all
components have the same version. Please repair the situation by reinstalling
pymupdf using repair parameters of pip:
|`pip install --force-reinstall --no-cache-dir pymupdf`.
||Installation data:|{'|'.join(f"{k} == {v}" for k, v in pymupdf_versions.items() if k != 'pymupdf_lite')}"""

_pymupdf_feature_list = [
    (
        "pymupdf_fonts",
        "1.0.4",
        "Additional Fonts",
        "An optional package that makes more fonts available to PyMuPDF programmers.",
    ),
    (
        "pymupdf_office",
        pymupdf.__version__,
        "Extended Support for Office Documents",
        "A commercial extension that handles Office files like native documents. Install via 'pip install pymupdf-office', and obtain a license key from website:|https://pymupdf.io/office",
    ),
    (
        "pymupdf_charts",
        "0.1.0",
        "Extended Support for Charts",
        "An optional extension that can detect tables in images and graphics. Install via 'pip install pymupdf-charts' for chart detection only, or 'pip install pymupdf-charts[table]' for full functionality.",
    ),
]

_other_feature_list = [
    (
        "tesseract",
        "4.0.0",
        "Tesseract OCR Engine",
        "A popular OCR engine that PyMuPDF can use during document extraction.",
    ),
    (
        "rapidocr",
        "3.9.2",
        "RapidOCR Engine",
        "An OCR engine that PyMuPDF can use during document extraction.\nIts installation is strongly recommended for much better OCR results\nthan with Tesseract OCR alone.",
    ),
    (
        "Pillow",
        "0",
        "Python Imaging Library",
        "A popular image library that PyMuPDF can use to deal with exotic image formats.",
    ),
    (
        "pandas",
        "0",
        "Data Analysis Library",
        "A popular data analysis library that PyMuPDF can use for storing tables as DataFrames.",
    ),
]


def _detect_problems(components):
    """Detect problems with the given PyMuPDF component.

    Returns a tuple (ok, message) where ok is a boolean indicating whether
    all components are fine, and message is a string describing any issues.
    """
    ok = True
    message = None
    if PYFULL and PYLITE:
        ok = False
        message = recipe1
    elif PYLITE and (
        pymupdf_versions.get("pymupdf4llm") or pymupdf_versions.get("pymupdf_layout")
    ):
        ok = False
        message = recipe2
    elif (
        PYFULL
        and len(
            set(
                [
                    pymupdf_versions.get("pymupdf4llm"),
                    pymupdf_versions.get("pymupdf_layout"),
                    pymupdf_versions.get("pymupdf"),
                ]
            )
        )
        > 1
    ):
        ok = False
        message = recipe3

    return ok, message


def _in_docker():
    """Detect whether we are running inside a Docker container."""
    # A: /.dockerenv
    if pathlib.Path("/.dockerenv").exists():
        return True

    # B: /proc/1/cgroup markers
    cgroup = pathlib.Path("/proc/1/cgroup")
    if cgroup.exists():
        try:
            text = cgroup.read_text(encoding="utf-8", errors="ignore")
            markers = ("docker", "containerd", "kubepods", "podman")
            if any(m in text for m in markers):
                return True
        except Exception:
            pass

    # C: /proc/1/mountinfo markers
    mountinfo = pathlib.Path("/proc/1/mountinfo")
    if mountinfo.exists():
        try:
            text = mountinfo.read_text(encoding="utf-8", errors="ignore")
            if "overlay" in text or "/docker/containers/" in text:
                return True
        except Exception:
            pass

    return False


def _in_pyinstaller():
    """Detect PyInstaller frozen executable."""
    return getattr(sys, "frozen", False) is True


def _in_nuitka():
    """Detect Nuitka compiled binary."""
    return "__compiled__" in globals()


def _in_frozen():
    """Generic detection for any frozen executable."""
    return getattr(sys, "frozen", False) or _in_nuitka()


def _read_only_python():
    """Detect whether the Python executable is in a read-only location."""
    try:
        testfile = pathlib.Path(sys.executable).with_suffix(".rwtest")
        testfile.write_text("x", encoding="utf-8")
        testfile.unlink()
        return False
    except Exception:
        return True


def _silent_mode():
    """Determine whether configuration changes should be reported.

    Reporting configurations is suppressed when:
    - environment variable PYMUPDF_SILENT_CONFIG=1 is set
    """
    # Explicit override by user
    if os.getenv("PYMUPDF_SILENT_CONFIG") == "1":
        return True
    return False


def _read_only_mode():
    """Determine whether PyMuPDF is operating in read-only mode.

    Read-Only Mode is active when:
    - running in Docker
    - running in PyInstaller / Nuitka / frozen executable
    - running in a read-only Python
    """
    if _in_docker():
        return True
    if _in_frozen():
        return True
    if _in_nuitka():
        return True
    if _in_pyinstaller():
        return True
    if _read_only_python():
        return True

    return False


def _get_text_hash(text):
    """Return the MD5 hash of the given text."""
    md5 = hashlib.md5()
    md5.update(text.encode("utf-8"))
    return md5.hexdigest()


def _get_environment_path():
    """Return path to user's platform-specific PyMuPDF config folder."""
    return (
        platformdirs.user_config_path(appname="pymupdf", appauthor=False)
        / "environments"
    )


def _get_tesseract_version():
    """Return the version of the installed Tesseract OCR engine.

    This is not a Python package, so we must query its version using
    the command line.
    """
    try:
        out = subprocess.check_output(
            ["tesseract", "--version"], stderr=subprocess.STDOUT
        )
        line = out.decode().splitlines()[0]
        return line.split()[-1]
    except Exception:
        return None


def _get_pkg_version(name: str):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _check_installed_package_version(pack, vsn):
    if pack == "tesseract":  # this is not a Python package!
        version = _get_tesseract_version()
    else:
        version = _get_pkg_version(pack)
    if version is None:
        return 2, None

    # Make version number numeric by keeping only digits and dots.
    # Needed to compare version numbers correctly.
    version = "".join([c for c in version if c in "0123456789."])
    version_tuple = tuple(map(int, version.split(".")))
    vsn_tuple = tuple(map(int, vsn.split(".")))
    if vsn_tuple <= version_tuple:
        return 0, version
    else:
        return 1, version


def _build_feature_dict(feature_list):
    """
    Builds a dict {package_name: info_dict} for the given list of
    (pack, required_version, short, desc) tuples.
    """
    _STATE_LABELS = {
        0: "installed",
        1: "outdated",
        2: "missing",
    }

    result = {}
    for pack, vsn, short, desc in feature_list:
        state, installed_version = _check_installed_package_version(pack, vsn)
        result[pack] = {
            "required_version": vsn,
            "installed_version": installed_version,
            "status": _STATE_LABELS[state],
            "short": short,
            "desc": desc,
        }
    return result


def _print_text(text):
    text_split = text.split("|")
    for t in text_split:
        pymupdf.message(
            textwrap.fill(
                t,
                width=60,
                initial_indent="    ",
                subsequent_indent="    ",
            )
        )


def _print_feature_dict(title, feature_dict):
    """Output the feature dictionary in a readable format."""
    pymupdf.message(f"\n{title}")
    pymupdf.message("=" * len(title))
    max_pack_len = max(len(pack) for pack in feature_dict.keys()) + 2
    pack_fmt = f"  {{:<{max_pack_len}}}"
    max_version_len = (
        max(len(info["required_version"]) for info in feature_dict.values()) + 2
    )
    max_version_len = max(max_version_len, len("Min.Version") + 2)
    version_fmt = f"{{:<{max_version_len}}}"
    header = f"{'Package':<{max_pack_len+2}}{'Min.Version':<{max_version_len}}Status"
    pymupdf.message(header)
    pymupdf.message("-" * max(60, len(header) + 15))
    for pack, info in feature_dict.items():
        status = info["status"]
        vsn = info["required_version"]
        if vsn == "0":
            vsn = "any"
        this_version = info["installed_version"]
        if status == "missing":
            pymupdf.message(
                pack_fmt.format(pack) + version_fmt.format(vsn) + "not installed"
            )
            _print_text(info["desc"])
        elif status == "outdated":
            pymupdf.message(
                pack_fmt.format(pack)
                + version_fmt.format(vsn)
                + f"installed: {this_version} (out of date)"
            )
            _print_text(info["short"])
        elif status == "installed":
            if vsn == "any" or vsn != this_version:
                pymupdf.message(
                    pack_fmt.format(pack)
                    + version_fmt.format(vsn)
                    + f"installed: {this_version}"
                )
            else:
                pymupdf.message(
                    pack_fmt.format(pack) + version_fmt.format(vsn) + "installed"
                )

            _print_text(info["short"])
        pymupdf.message()


def _collect_features():
    """
    Determines the install status of all the different packages that
    contribute to PyMuPDF features (both default and optional ones) and
    stores the results in two dictionaries:

    - pymupdf_components: the PyMuPDF packages themselves
    - other_packages: useful third-party packages PyMuPDF can use

    Returns:
        tuple[dict, dict]: (pymupdf_components, other_packages)
    """
    pymupdf_components = _build_feature_dict(_pymupdf_feature_list)
    other_packages = _build_feature_dict(_other_feature_list)
    return pymupdf_components, other_packages


def _get_config(config_filename):
    """Retrieve the config data from the configurations folder."""
    path = _get_environment_path() / config_filename
    if path.exists():
        return json.loads(path.read_text())
    return None


def _make_new_config(pymupdf_components, other_packages):
    """Creates a new configuration dictionary for PyMuPDF."""
    return {
        "python_executable": pathlib.Path(sys.executable).as_posix(),
        "python_version": sys.version,
        "pymupdf": {
            "pymupdf_version": pymupdf.__version__,
            "pymupdf_full": PYFULL,
            "pymupdf_lite": PYLITE,
        },
        "pymupdf_components": pymupdf_components,
        "other_packages": other_packages,
    }


def _put_config(config_data):
    """Store the current configuration of PyMuPDF."""
    path = _get_environment_path()  # user's platform-specific config folder
    print(f"Configuration path: '{path}'")
    try:  # attempt to create the config folder and write the config file
        filename = _get_text_hash(sys.executable) + ".json"
        path.mkdir(parents=True, exist_ok=True)
        path = path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=1)
        return True  # return indicating success
    except Exception as e:
        pymupdf.message(f"Failed to write config: {e}")
        return False


def _print_config(config_data):
    pymupdf.message("Python Executable")
    pymupdf.message("=================")
    pymupdf.message(f"{config_data['python_executable']}")
    pymupdf.message()
    pymupdf.message("Python Version")
    pymupdf.message("==============")
    pymupdf.message(f"{config_data['python_version']}")
    pymupdf.message()
    pymupdf_version = config_data["pymupdf"]["pymupdf_version"]
    pymupdf_full = config_data["pymupdf"]["pymupdf_full"]
    pymupdf_lite = config_data["pymupdf"]["pymupdf_lite"]
    if pymupdf_full:
        pymupdf.message(f"PyMuPDF full version {pymupdf_version}")
    elif pymupdf_lite:
        pymupdf.message(f"PyMuPDF lite version {pymupdf_version}")
        pymupdf.message(
            "Consider upgrading to the full version for advanced layout features."
        )
    pymupdf.message()
    _print_feature_dict("PyMuPDF Configuration", config_data["pymupdf_components"])
    _print_feature_dict("Useful Third-Party Packages", config_data["other_packages"])


def config():
    """Updates and reports the configuration fingerprint if it has changed.

    Public method.
    PyMuPDF configurations are collected in the user's platform-specific
    configuration folder. Each configuration is uniquely identified by the MD5
    hash value of the Python executable path name.
    """
    if _read_only_mode():
        # we skip all configuration-oriented work
        return
    # collect the current features of PyMuPDF and other packages
    pymupdf_components, other_packages = _collect_features()
    ok, message = _detect_problems(pymupdf_components)
    if not ok:
        _print_text(message)
        return
    config_filename = _get_text_hash(sys.executable) + ".json"
    old_config = _get_config(config_filename)
    new_config = _make_new_config(pymupdf_components, other_packages)
    old_set = set()
    new_set = (
        set(new_config["pymupdf"].items())
        | set(
            (k, v["installed_version"])
            for k, v in new_config["pymupdf_components"].items()
        )
        | set(
            (k, v["installed_version"]) for k, v in new_config["other_packages"].items()
        )
    )
    if old_config is not None:
        old_set = (
            set(old_config["pymupdf"].items())
            | set(
                (k, v["installed_version"])
                for k, v in old_config["pymupdf_components"].items()
            )
            | set(
                (k, v["installed_version"])
                for k, v in old_config["other_packages"].items()
            )
        )
    if old_config is not None and old_set == new_set:
        # nothing has changed
        return
    else:
        if not _silent_mode():
            if old_config is None:
                pymupdf.message("Configuration is new.\n")
            else:
                pymupdf.message("Configuration has changed.\n")
            _print_config(new_config)
        if not _read_only_mode():
            _put_config(new_config)


def report_config():
    """Report this configuration overriding silent mode.

    Public method.
    """
    pymupdf_components, other_packages = _collect_features()
    new_config = _make_new_config(pymupdf_components, other_packages)
    _print_config(new_config)


def export_config():
    """Export this configuration as a JSON string overriding silent mode.

    Public method.
    """
    pymupdf_components, other_packages = _collect_features()
    new_config = _make_new_config(pymupdf_components, other_packages)
    return json.dumps(new_config)


def report_configs():
    """Report all saved PyMuPDF configurations.

    Public method.
    Outputs a report for all configurations stored in the environment path.
    """
    delimiter = "=" * 80
    env_path = _get_environment_path()
    if not env_path.exists():
        pymupdf.message("No configuration found.")
        return
    for config_path in env_path.glob("*.json"):
        config_data = json.loads(config_path.read_text(encoding="utf-8"))
        pymupdf.message("\n")
        pymupdf.message(delimiter)
        pymupdf.message(f"Configuration from {config_path.name}")
        pymupdf.message(delimiter)
        _print_config(config_data)
