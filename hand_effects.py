"""Entry point aplikasi Hand Effects.

Jalankan dengan:
    python hand_effects.py
    python hand_effects.py --url http://IP-HP:8080/video
"""

import argparse

from handfx.app import main

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Efek kamera interaktif berbasis gestur tangan."
    )
    parser.add_argument(
        "--url",
        help="URL stream kamera, mis. http://IP-HP:8080/video (IP Webcam)",
    )
    args = parser.parse_args()
    main(url=args.url)
