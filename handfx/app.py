"""Loop utama aplikasi Hand Effects."""

import time

import cv2
import mediapipe as mp

from .audio import MusicPlayer, SoundBoard
from .camera import open_source, open_url_with_frame, select_camera
from .config import (
    CAMERA_URL,
    DISPLAY_WIDTH,
    DROIDCAM_URL,
    HAND_MODEL,
    HEART_MAX_PARTICLES,
    HEART_SPAWN_EVERY,
    HOLD_TIME,
    MIRROR,
    PROCESS_WIDTH,
    SEG_MODEL,
    WIN,
)
from .effects import Disco, Hearts, MagicTrail, Rain
from .gestures import fingers_up, is_finger_heart, is_rock, is_thumb_down, two_hand_heart
from .models import ensure_models

mp_draw = mp.tasks.vision.drawing_utils
HAND_CONNECTIONS = mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS


class HandEffectsApp:
    """Menyimpan state aplikasi supaya loop utama lebih mudah dirawat."""

    def __init__(self, cap, cfg):
        self.cap = cap
        self.cfg = cfg

        self.rain = Rain()
        self.hearts = Hearts()
        self.disco = Disco()
        self.magic_trail = MagicTrail()

        self.music = MusicPlayer()
        self.sfx = SoundBoard()

        self.last_seen = {"rain": 0.0, "heart": 0.0, "disco": 0.0}
        self.power = {"rain": 1, "heart": 1, "disco": 1}
        self.was_active = {"rain": False, "heart": False, "disco": False}

        self.display_width = DISPLAY_WIDTH
        self.need_resize = True
        self.fullscreen = False
        self.spawn_tick = 0
        self.frame_ts = 0
        self.fail_count = 0

        self.hands = None
        self.selfie = None

    # ------------------------------------------------------------- setup ---
    def setup(self):
        ensure_models()
        self.music.start()

        hand_opts = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=HAND_MODEL),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        seg_opts = mp.tasks.vision.ImageSegmenterOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=SEG_MODEL),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            output_confidence_masks=True,
            output_category_mask=False,
        )
        self.hands = mp.tasks.vision.HandLandmarker.create_from_options(hand_opts)
        self.selfie = mp.tasks.vision.ImageSegmenter.create_from_options(seg_opts)

    # ------------------------------------------------------------ proses ---
    def process(self, raw):
        """Terima frame kamera mentah, kembalikan frame yang sudah diberi efek."""
        if MIRROR:
            raw = cv2.flip(raw, 1)  # mode cermin
        fh, fw = raw.shape[:2]

        # gambar kecil untuk deteksi (ringan), gambar besar untuk ditampilkan
        if fw > PROCESS_WIDTH:
            small = cv2.resize(raw, (PROCESS_WIDTH, int(fh * PROCESS_WIDTH / fw)))
        else:
            small = raw
        if fw != self.display_width:
            frame = cv2.resize(raw, (self.display_width,
                                     int(fh * self.display_width / fw)))
        else:
            frame = raw
        h, w = frame.shape[:2]
        S = w / 640.0
        now = time.time()

        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        # timestamp harus naik terus untuk mode VIDEO
        self.frame_ts = max(self.frame_ts + 1, int(now * 1000))
        res = self.hands.detect_for_video(mp_image, self.frame_ts)

        counts = {"rain": 0, "heart": 0, "disco": 0}
        heart_pts = []  # (x, y, jumlah hati yang muncul)
        big_pts = []    # posisi hati besar
        magic_points = []

        if res.hand_landmarks:
            hand_list = res.hand_landmarks
            center = two_hand_heart(hand_list)  # cek love 2 tangan lebih dulu

            for i, lm in enumerate(res.hand_landmarks):
                mp_draw.draw_landmarks(frame, lm, HAND_CONNECTIONS)
                up = fingers_up(lm)
                if up[1]:
                    magic_points.append((i, lm[8].x * w, lm[8].y * h))

                if center:
                    counts["heart"] += 1
                elif is_finger_heart(lm, up):
                    counts["heart"] += 1
                    px = (lm[4].x + lm[8].x) / 2 * w
                    py = (lm[4].y + lm[8].y) / 2 * h
                    heart_pts.append((px, py, 2))   # sedang (awal 3)
                    big_pts.append((px, py))
                elif is_thumb_down(lm, up):
                    counts["rain"] += 1
                elif is_rock(lm, up):
                    counts["disco"] += 1

            if center:
                cxp, cyp = center[0] * w, center[1] * h
                heart_pts.append((cxp, cyp, 4))     # sedang (awal 6)
                big_pts.append((cxp, cyp))

        for key, count in counts.items():
            if count > 0:
                self.last_seen[key] = now
                self.power[key] = min(2, count)  # 2 tangan = efek lebih heboh

        # efek suara hanya saat gestur baru mulai (bukan tiap frame)
        for key in counts:
            active = now - self.last_seen[key] < HOLD_TIME
            if active and not self.was_active[key]:
                self.sfx.play(key)
            self.was_active[key] = active

        # segmentasi badan hanya dihitung saat disko aktif (supaya ringan)
        mask = None
        if now - self.last_seen["disco"] < HOLD_TIME or self.disco.intensity > 0.05:
            try:
                seg_res = self.selfie.segment_for_video(mp_image, self.frame_ts)
                mask = seg_res.confidence_masks[0].numpy_view()
                if mask.ndim == 3:          # (h, w, 1) -> (h, w)
                    mask = mask[..., 0]
            except Exception:
                mask = None

        # terapkan efek
        frame = self.rain.update_draw(
            frame, now - self.last_seen["rain"] < HOLD_TIME, self.power["rain"], now)
        frame = self.disco.update_draw(
            frame, now - self.last_seen["disco"] < HOLD_TIME,
            self.power["disco"], mask, now)

        # hati muncul lebih jarang dan jumlah total dibatasi
        self.spawn_tick += 1
        if (self.spawn_tick % HEART_SPAWN_EVERY == 0
                and len(self.hearts.particles) < HEART_MAX_PARTICLES):
            for (hx, hy, count) in heart_pts:
                self.hearts.spawn(hx, hy, count, S)
        self.hearts.update_draw(frame, big_pts, S, now)
        frame = self.magic_trail.update_draw(frame, magic_points, S)

        return frame

    # ------------------------------------------------------------ kontrol ---
    def handle_key(self, key):
        """Tangani tombol. Return False kalau aplikasi harus berhenti."""
        if key == ord("q"):
            return False
        if key == ord("f"):
            self.fullscreen = not self.fullscreen
            cv2.setWindowProperty(
                WIN, cv2.WND_PROP_FULLSCREEN,
                cv2.WINDOW_FULLSCREEN if self.fullscreen else cv2.WINDOW_NORMAL)
            if not self.fullscreen:
                self.need_resize = True
        elif key in (ord("+"), ord("=")):
            self.display_width = min(1600, self.display_width + 160)
            self.need_resize = True
        elif key in (ord("-"), ord("_")):
            self.display_width = max(640, self.display_width - 160)
            self.need_resize = True
        elif key == ord("c"):  # buka lagi menu pilih kamera
            self.cap.release()
            new_cap, new_cfg = select_camera(self.cfg)
            if new_cap is None:
                return False
            self.cap, self.cfg = new_cap, new_cfg
            self.need_resize = True
        elif key == ord("m"):
            self.music.toggle()
        elif key == ord(","):
            self.music.prev()
        elif key == ord("."):
            self.music.next()
        elif key == ord("["):
            self.music.change_volume(-0.1)
        elif key == ord("]"):
            self.music.change_volume(0.1)
        return True

    # --------------------------------------------------------------- loop ---
    def _reconnect(self):
        """Buka ulang sumber kamera, mis. saat stream WiFi sempat putus."""
        try:
            self.cap.release()
        except Exception:
            pass
        cap = open_source(self.cfg)
        if cap is not None:
            self.cap = cap

    def run(self):
        try:
            self.setup()
            cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
            while True:
                ok, raw = self.cap.read()
                if not ok:
                    self.fail_count += 1
                    if self.fail_count >= 30:  # sekitar 1 detik tanpa frame
                        self.fail_count = 0
                        self._reconnect()
                    if cv2.waitKey(10) & 0xFF == ord("q"):
                        break
                    continue
                self.fail_count = 0

                frame = self.process(raw)
                if self.need_resize:
                    cv2.resizeWindow(WIN, frame.shape[1], frame.shape[0])
                    self.need_resize = False
                cv2.imshow(WIN, frame)

                key = cv2.waitKey(1) & 0xFF
                if cv2.getWindowProperty(WIN, cv2.WND_PROP_VISIBLE) < 1:
                    break
                if not self.handle_key(key):
                    break
                self.music.update()
        finally:
            self.close()

    def close(self):
        for task in (self.hands, self.selfie):
            if task is not None:
                try:
                    task.close()
                except Exception:
                    pass
        self.hands = None
        self.selfie = None

        self.sfx.stop()
        self.music.stop()
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()


def main(url=None):
    ensure_models()  # unduh model dulu supaya tidak gagal setelah pilih kamera

    url = url or CAMERA_URL
    if url:
        cap, _ = open_url_with_frame(url)
        if cap is None:
            print(f"Tidak bisa membuka URL kamera: {url}")
            print("Pastikan HP dan PC di WiFi yang sama, aplikasi kamera di HP")
            print("sedang aktif, dan URL-nya benar.")
            print("Contoh DroidCam: http://IP-HP:4747/video")
            print("Contoh IP Webcam: http://IP-HP:8080/video")
            return
        cfg = url
    elif DROIDCAM_URL:
        print(f"Mencari kamera HP (DroidCam) di {DROIDCAM_URL} ...")
        cap, _ = open_url_with_frame(DROIDCAM_URL)
        if cap is None:
            print("Kamera HP tidak ditemukan atau sedang dipakai aplikasi lain.")
            print("  - Pastikan aplikasi DroidCam di HP terbuka dan satu WiFi dengan PC.")
            print("  - Tutup DroidCam Client di PC (klik kanan ikon tray > Quit).")
            print("  - Atau pakai URL lain: python hand_effects.py --url <URL>")
            print("Membuka menu pilih kamera...\n")
            cap, cfg = select_camera()
        else:
            print(f"Terhubung ke kamera HP: {DROIDCAM_URL}")
            cfg = DROIDCAM_URL
    else:
        cap, cfg = select_camera()

    if cap is None:
        print("Keluar.")
        return
    HandEffectsApp(cap, cfg).run()
