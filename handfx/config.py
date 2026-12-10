"""Konfigurasi dan konstanta aplikasi Hand Effects."""

import os

import cv2

# ------------------------------------------------------------------ path ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")
HAND_MODEL = os.path.join(MODEL_DIR, "hand_landmarker.task")
SEG_MODEL = os.path.join(MODEL_DIR, "selfie_segmenter.tflite")

MUSIC_DIR = os.path.join(BASE_DIR, "music")
SOUND_DIR = os.path.join(BASE_DIR, "sounds")

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
# Gambar hati untuk efek love (latar hitam otomatis dibuat transparan).
HEART_IMAGE = os.path.join(ASSET_DIR, "heart_love.png")

MODEL_URLS = {
    HAND_MODEL: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
                "hand_landmarker/float16/1/hand_landmarker.task",
    SEG_MODEL: "https://storage.googleapis.com/mediapipe-models/image_segmenter/"
               "selfie_segmenter/float16/1/selfie_segmenter.tflite",
}

# -------------------------------------------------------------- tampilan ---
DISPLAY_WIDTH = 640     # ukuran jendela (coba 1280 kalau mau lebih besar)
PROCESS_WIDTH = 480     # lebar gambar untuk deteksi tangan (makin kecil makin ringan)
HOLD_TIME = 0.10        # efek tetap aktif sebentar setelah gestur hilang
MIRROR = False          # True kalau gambar kamera mau dibalik seperti cermin
WIN = "Hand Effects"

# --- pengaturan efek love (ubah di sini kalau mau lebih ramai / sepi) ---
HEART_SPAWN_EVERY = 2     # hati muncul tiap N frame (makin besar = makin jarang)
HEART_MAX_PARTICLES = 70  # batas total partikel love di layar

TIPS = [4, 8, 12, 16, 20]
PIPS = [2, 6, 10, 14, 18]
FINGER_NAMES = ["Jempol", "Telunjuk", "Tengah", "Manis", "Kelingking"]

# ---------------------------------------------------------------- kamera ---
BACKENDS = [("MSMF", cv2.CAP_MSMF), ("DSHOW", cv2.CAP_DSHOW), ("AUTO", cv2.CAP_ANY)]
FORMATS = [None, "MJPG", "YUY2"]
# 1280x720 ditaruh pertama karena DroidCam hanya mengirim frame di resolusi
# native-nya. Kalau tidak ada frame, aplikasi otomatis mencoba resolusi lain.
SIZES = [(1280, 720), (640, 480), (1920, 1080)]
MAX_INDEX = 10  # cek kamera index 0 sampai 9 (virtual webcam HP kadang di index atas)

# Isi URL di sini kalau ingin langsung memakai stream HP tanpa menu kamera.
#   IP Webcam (Android) : "http://IP-HP:8080/video"
#   DroidCam web        : "http://IP-HP:4747/video"
# Kosongkan ("") untuk memakai menu pilih kamera seperti biasa.
CAMERA_URL = ""

# Isi URL DroidCam di sini untuk menghubungkan kamera HP secara otomatis.
# Kosongkan untuk memilih kamera dari menu.
DROIDCAM_URL = ""

# ----------------------------------------------------------------- audio ---
AUDIO_EXTENSIONS = (".mp3", ".ogg", ".wav", ".flac")
MUSIC_VOLUME = 0.40   # volume awal musik latar (0.0 - 1.0)
SFX_VOLUME = 0.60     # volume efek suara gestur
SFX_COOLDOWN = 1.5    # jeda minimal sebelum efek suara yang sama diputar lagi
