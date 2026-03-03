"""Thin wrapper around pantab for DataFrame <-> .hyper integration."""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

from tabl.exceptions import ExtractDependencyError

if TYPE_CHECKING:
    import pandas as pd


def _require_pantab():
    try:
        import pantab
        return pantab
    except ImportError:
        raise ExtractDependencyError(
            "pantab is required for extract operations. "
            "Install it with: pip install tabl[extract]"
        )


def dataframe_to_hyper(
    df: pd.DataFrame,
    hyper_path: str | Path,
    table: str = "Extract",
    *,
    table_mode: str = "w",
    **kwargs: Any,
) -> Path:
    """
    Write a DataFrame to a .hyper file.

    Args:
        df: The pandas DataFrame to write
        hyper_path: Path for the output .hyper file
        table: Table name inside the .hyper file
        table_mode: 'w' to overwrite, 'a' to append
    """
    pantab = _require_pantab()
    hyper_path = Path(hyper_path)
    pantab.frame_to_hyper(df, str(hyper_path), table=table, table_mode=table_mode, **kwargs)
    return hyper_path


def hyper_to_dataframe(
    hyper_path: str | Path,
    table: str = "Extract",
    **kwargs: Any,
) -> pd.DataFrame:
    """Read a .hyper file into a DataFrame."""
    pantab = _require_pantab()
    return pantab.frame_from_hyper(str(hyper_path), table=table, **kwargs)


def refresh_extract_from_dataframe(
    twbx_path: str | Path,
    df: pd.DataFrame,
    hyper_filename: str = "Data/Extract.hyper",
    table: str = "Extract",
) -> None:
    """
    Replace the .hyper extract inside a .twbx with data from a DataFrame.

    This is the key workflow for programmatic extract refreshes.
    """
    from tabl._packaging import inject_file_into_twbx

    pantab = _require_pantab()

    with tempfile.TemporaryDirectory(prefix="tabl_extract_") as tmp_dir:
        hyper_path = Path(tmp_dir) / "extract.hyper"
        pantab.frame_to_hyper(df, str(hyper_path), table=table)
        inject_file_into_twbx(twbx_path, hyper_path, hyper_filename)
