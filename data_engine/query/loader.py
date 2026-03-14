from pathlib import Path

import pandas as pd


SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def load_dataframe_from_file(file_path: Path) -> pd.DataFrame:
    ext = file_path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {ext}")

    if ext == ".csv":
        return pd.read_csv(file_path)
    return pd.read_excel(file_path)
