"""Hand Effects - efek kamera interaktif berbasis gestur tangan."""

import os

# Harus diset sebelum OpenCV / pygame diimpor.
os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

__version__ = "2.0.0"
