"""Pemilihan dan pengaturan kamera."""

import time

import cv2
import numpy as np

from .config import BACKENDS, FORMATS, MAX_INDEX, SIZES


def open_cam(index, b, f, s):
    """Buka kamera sesuai pilihan. Return cap atau None."""
    cap = cv2.VideoCapture(index, BACKENDS[b][1])
    if not cap.isOpened():
        cap.release()
        return None
    fourcc = FORMATS[f]
    if fourcc:
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, SIZES[s][0])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, SIZES[s][1])
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # kurangi antrean frame
    return cap


def _grab_first_frame(cap, tries=15, delay=0.03):
    """Baca frame pertama; beri waktu kamera virtual untuk mulai mengirim."""
    for _ in range(tries):
        ok, frame = cap.read()
        if ok and frame is not None:
            return frame
        time.sleep(delay)
    return None


def open_cam_with_frame(index, b, f, s):
    """
    Buka kamera dan pastikan benar-benar ada frame.

    Beberapa virtual webcam (mis. DroidCam) hanya mau resolusi native
    tertentu. Kalau resolusi pilihan tidak menghasilkan frame, coba
    resolusi lain secara otomatis.

    Return (cap, size_index, frame) atau (None, s, None).
    """
    cap = open_cam(index, b, f, s)
    if cap is None:
        return None, s, None
    frame = _grab_first_frame(cap)
    if frame is not None:
        return cap, s, frame
    cap.release()
    time.sleep(0.15)  # beri driver waktu melepas device sebelum dibuka lagi

    for si in range(len(SIZES)):
        if si == s:
            continue
        cap = open_cam(index, b, f, si)
        if cap is None:
            continue
        frame = _grab_first_frame(cap)
        if frame is not None:
            return cap, si, frame
        cap.release()

    return None, s, None


def _read_first_frame(cap, tries=30, delay=0.03):
    """Baca frame pertama dari stream jaringan; beri waktu stream dimulai."""
    for _ in range(tries):
        ok, frame = cap.read()
        if ok and frame is not None and frame.size:
            return frame
        time.sleep(delay)
    return None


def open_url(url):
    """Buka stream kamera dari URL (MJPEG/HTTP/RTSP), mis. IP Webcam/DroidCam."""
    for backend in (cv2.CAP_FFMPEG, cv2.CAP_ANY):
        cap = cv2.VideoCapture(url, backend)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            return cap
        cap.release()
    return None


def open_url_with_frame(url):
    """Buka URL dan pastikan benar-benar ada frame. Return (cap, frame)."""
    cap = open_url(url)
    if cap is None:
        return None, None
    frame = _read_first_frame(cap)
    if frame is None:
        cap.release()
        return None, None
    return cap, frame


def open_source(cfg):
    """Buka sumber kamera dari cfg (tuple pengaturan atau string URL)."""
    if isinstance(cfg, str):
        return open_url(cfg)
    return open_cam(*cfg)


def cfg_text(cfg):
    if isinstance(cfg, str):
        return f"URL: {cfg}"
    index, b, f, s = cfg
    fmt = FORMATS[f] or "default"
    return f"Kamera {index} | {BACKENDS[b][0]} | {fmt} | {SIZES[s][0]}x{SIZES[s][1]}"


def select_camera(current=None):
    """
    Jendela pilih kamera dengan preview langsung.
      n / p = kamera berikutnya / sebelumnya
      b     = ganti backend (MSMF / DSHOW / AUTO)
      f     = ganti format (default / MJPG / YUY2)
      r     = ganti resolusi
      u     = masukkan URL stream kamera (IP Webcam / DroidCam web)
      ENTER = pakai kamera ini
      q     = keluar
    Return (cap, cfg) atau (None, None).
    """
    if isinstance(current, str):
        url = current
        index, b, f, s = 0, 0, 0, 0
    else:
        url = None
        index, b, f, s = current if current else (0, 0, 0, 0)

    win = "Pilih Kamera"
    cap = None
    need_open = True

    while True:
        if need_open:
            if cap is not None:
                cap.release()
                cap = None
            if url:
                cap = open_source(url)
            else:
                cap, s, _ = open_cam_with_frame(index, b, f, s)
            need_open = False

        frame = None
        if cap is not None:
            ok, frame = cap.read()
            if not ok:
                frame = None

        if frame is None:
            view = np.zeros((480, 640, 3), np.uint8)
            cv2.putText(view, "Tidak ada gambar dari pengaturan ini",
                        (30, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(view, "Kamera HP lewat DroidCam (tanpa Client):",
                        (30, 215), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
            cv2.putText(view, "http://IP-HP:4747/video",
                        (30, 245), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            cv2.putText(view, "IP Webcam: http://IP-HP:8080/video",
                        (30, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            cv2.putText(view, "Webcam lokal: periksa resolusi, backend, dan format",
                        (30, 315), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            cv2.putText(view, "Tutup Chrome/Teams/Zoom yang sedang memakai kamera",
                        (30, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 165, 255), 1)
        else:
            view = frame.copy()
            if view.shape[1] > 960:
                nh = int(view.shape[0] * 960 / view.shape[1])
                view = cv2.resize(view, (960, nh))

        vh, vw = view.shape[:2]
        cv2.rectangle(view, (0, 0), (vw, 62), (0, 0, 0), -1)
        cv2.putText(view, cfg_text(url if url else (index, b, f, s)), (10, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
        cv2.imshow(win, view)

        key = cv2.waitKey(30) & 0xFF
        if cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1:
            key = ord("q")

        if key in (13, 32):  # ENTER / SPASI
            if cap is not None and frame is not None:
                cv2.destroyWindow(win)
                cv2.waitKey(1)
                return cap, (url if url else (index, b, f, s))
        elif key == ord("q"):
            if cap is not None:
                cap.release()
            cv2.destroyAllWindows()
            return None, None
        elif key == ord("u"):
            try:
                text = input(
                    "URL kamera (contoh http://IP-HP:8080/video): "
                ).strip()
            except (EOFError, KeyboardInterrupt):
                text = ""
            if text:
                url = text
                need_open = True
            cv2.waitKey(1)
        elif key == ord("n"):
            url = None
            index = (index + 1) % MAX_INDEX
            need_open = True
        elif key == ord("p"):
            url = None
            index = (index - 1) % MAX_INDEX
            need_open = True
        elif key == ord("b"):
            url = None
            b = (b + 1) % len(BACKENDS)
            need_open = True
        elif key == ord("f"):
            url = None
            f = (f + 1) % len(FORMATS)
            need_open = True
        elif key == ord("r"):
            url = None
            s = (s + 1) % len(SIZES)
            need_open = True
