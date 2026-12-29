"""Load, combine, and persist spam/ham training data."""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from src.config import (
    DATASET_PATH,
    RAW_DATA_DIR,
    UCI_SMS_ZIP_URL,
    ensure_directories,
)
from src.seed_data import SEED_EMAILS


def _read_uci_archive(content: bytes) -> pd.DataFrame:
    """Parse the UCI SMSSpamCollection zip archive into a DataFrame."""
    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        raw_bytes = zf.read("SMSSpamCollection")
    text = raw_bytes.decode("utf-8", errors="replace")
    rows: list[tuple[str, str]] = []
    for line in text.splitlines():
        if "\t" not in line:
            continue
        label, message = line.split("\t", 1)
        label = label.strip().lower()
        message = message.strip()
        if label in {"spam", "ham"} and message:
            rows.append((label, message))
    return pd.DataFrame(rows, columns=["label", "text"])


def load_uci_sms_spam(
    raw_dir: Path = RAW_DATA_DIR,
    allow_download: bool = True,
) -> pd.DataFrame:
    """Load UCI SMS Spam Collection from local cache or download it.

    Returns an empty DataFrame with the expected columns if the dataset is
    unavailable offline and no local cache exists.
    """
    ensure_directories()
    cache_file = raw_dir / "smsspamcollection.tsv"
    if cache_file.exists():
        return pd.read_csv(cache_file, sep="\t", dtype=str).dropna()

    if not allow_download:
        return pd.DataFrame(columns=["label", "text"])

    try:
        request = urllib.request.Request(
            UCI_SMS_ZIP_URL, headers={"User-Agent": "spam-email-detector/1.0"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read()
        df = _read_uci_archive(content)
        df.to_csv(cache_file, sep="\t", index=False)
        return df
    except Exception as exc:  # noqa: BLE001 - offline fallback must never fail
        print(f"[data_loader] Warning: could not download UCI dataset ({exc}).")
        return pd.DataFrame(columns=["label", "text"])


def load_dataset(
    use_remote: bool = True,
    save_processed: bool = True,
) -> pd.DataFrame:
    """Build the combined training dataset.

    Combines UCI SMS spam/ham messages (when available) with curated email
    examples, normalizes labels to ``ham``/``spam``, drops duplicates and blanks,
    and adds a binary ``target`` column (``1`` = spam, ``0`` = ham).
    """
    frames: list[pd.DataFrame] = []
    uci_df = load_uci_sms_spam(allow_download=use_remote)
    if not uci_df.empty:
        frames.append(uci_df)

    seed_df = pd.DataFrame(SEED_EMAILS, columns=["label", "text"])
    frames.append(seed_df)

    df = pd.concat(frames, ignore_index=True)
    df["label"] = df["label"].astype(str).str.strip().str.lower()
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["label"].isin(["spam", "ham"])]
    df = df[df["text"].str.len() > 0]
    df = df.drop_duplicates(subset=["label", "text"]).reset_index(drop=True)
    df["target"] = (df["label"] == "spam").astype(int)
    df = df[["label", "text", "target"]]

    if save_processed:
        ensure_directories()
        df.to_csv(DATASET_PATH, index=False)

    return df


def load_or_build_dataset(
    refresh: bool = False,
    use_remote: bool = True,
) -> pd.DataFrame:
    """Load processed CSV from disk if available; otherwise build and save it."""
    if not refresh and DATASET_PATH.exists():
        df = pd.read_csv(DATASET_PATH).dropna(subset=["text"])
        df["text"] = df["text"].astype(str)
        df["target"] = (df["label"].astype(str).str.lower() == "spam").astype(int)
        return df
    return load_dataset(use_remote=use_remote, save_processed=True)
