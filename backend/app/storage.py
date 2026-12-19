from pathlib import Path
import uuid
import pandas as pd

BASE = Path(__file__).resolve().parents[1] / "data" / "uploads"
BASE.mkdir(parents=True, exist_ok=True)
_DATASETS: dict[str, pd.DataFrame] = {}
_META: dict[str, dict] = {}

def add_dataset(df: pd.DataFrame, name: str, source: str = "upload") -> str:
    dataset_id = str(uuid.uuid4())
    _DATASETS[dataset_id] = df.copy()
    _META[dataset_id] = {"id": dataset_id, "name": name, "source": source, "rows": len(df), "columns": len(df.columns)}
    return dataset_id

def get_dataset(dataset_id: str) -> pd.DataFrame:
    if dataset_id not in _DATASETS:
        raise KeyError("Dataset not found")
    return _DATASETS[dataset_id].copy()

def get_meta(dataset_id: str) -> dict:
    if dataset_id not in _META:
        raise KeyError("Dataset not found")
    return dict(_META[dataset_id])

def list_datasets() -> list[dict]:
    return list(_META.values())
