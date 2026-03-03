"""Handle .twb (plain XML) and .twbx (ZIP archive) file I/O."""
from __future__ import annotations

import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

from tabl._xml_helpers import parse_twb, serialize_xml
from tabl.exceptions import PackagingError

MINIMUM_SUPPORTED_VERSION = 18  # Tableau 2018.1+


def _find_twb_in_zip(zf: zipfile.ZipFile) -> str:
    """Find the .twb file inside a .twbx archive."""
    candidates = [n for n in zf.namelist() if n.endswith(".twb")]
    if not candidates:
        raise PackagingError("No .twb file found in .twbx archive")
    # Prefer top-level .twb
    top_level = [c for c in candidates if "/" not in c]
    return top_level[0] if top_level else candidates[0]


def load(path: str | Path) -> tuple[etree._ElementTree, Path, bool]:
    """
    Load a .twb or .twbx file.

    Returns:
        (xml_tree, working_path, is_twbx)
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    is_twbx = zipfile.is_zipfile(str(path))

    if is_twbx:
        tmp_dir = Path(tempfile.mkdtemp(prefix="tabl_"))
        with zipfile.ZipFile(str(path), "r") as zf:
            twb_name = _find_twb_in_zip(zf)
            zf.extractall(str(tmp_dir))
        twb_path = tmp_dir / twb_name
        tree = parse_twb(str(twb_path))
    else:
        tree = parse_twb(str(path))
        twb_path = path

    return tree, twb_path, is_twbx


def save_twb(tree: etree._ElementTree, path: str | Path) -> None:
    """Save the XML tree to a .twb file."""
    Path(path).write_bytes(serialize_xml(tree))


def save_twbx(
    tree: etree._ElementTree,
    twb_path: Path,
    output_path: str | Path,
) -> None:
    """Repackage a .twbx archive from a temp extraction directory."""
    output_path = Path(output_path)
    twb_path.write_bytes(serialize_xml(tree))

    extract_dir = twb_path.parent
    with zipfile.ZipFile(str(output_path), "w", zipfile.ZIP_DEFLATED) as zf:
        for root_dir, _dirs, files in os.walk(str(extract_dir)):
            for file in files:
                file_path = Path(root_dir) / file
                arcname = str(file_path.relative_to(extract_dir))
                zf.write(str(file_path), arcname)


def inject_file_into_twbx(
    twbx_path: str | Path,
    file_to_inject: str | Path,
    arcname: str,
) -> None:
    """Add or replace a file inside a .twbx archive (e.g., a .hyper extract)."""
    twbx_path = Path(twbx_path)
    file_to_inject = Path(file_to_inject)

    tmp_dir = Path(tempfile.mkdtemp(prefix="tabl_inject_"))
    try:
        with zipfile.ZipFile(str(twbx_path), "r") as zf:
            zf.extractall(str(tmp_dir))

        dest = tmp_dir / arcname
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(file_to_inject), str(dest))

        with zipfile.ZipFile(str(twbx_path), "w", zipfile.ZIP_DEFLATED) as zf:
            for root_dir, _dirs, files in os.walk(str(tmp_dir)):
                for file in files:
                    fp = Path(root_dir) / file
                    zf.write(str(fp), str(fp.relative_to(tmp_dir)))
    finally:
        shutil.rmtree(str(tmp_dir))
