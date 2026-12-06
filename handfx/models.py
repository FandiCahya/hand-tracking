"""Unduhan otomatis model MediaPipe Tasks."""

import os
import urllib.request

from .config import MODEL_DIR, MODEL_URLS


def ensure_models():
    """Pastikan file model tersedia; unduh otomatis kalau belum ada."""
    os.makedirs(MODEL_DIR, exist_ok=True)
    for path, url in MODEL_URLS.items():
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        name = os.path.basename(path)
        print(f"Mengunduh model {name} ...")
        try:
            urllib.request.urlretrieve(url, path)
        except Exception as exc:
            raise SystemExit(
                f"Gagal mengunduh {name}.\n"
                f"Unduh manual dari:\n  {url}\n"
                f"lalu simpan sebagai:\n  {path}\n"
                f"Error: {exc}"
            )
