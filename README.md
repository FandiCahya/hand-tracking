# Hand Effects

Efek kamera interaktif berbasis gestur tangan: hujan + petir, love, dan
disko + laser. Saat telunjuk diangkat, gerakannya meninggalkan jejak emas
berkilau dengan percikan bintang kecil.
Sekarang sudah dilengkapi musik latar dan efek suara gestur.

## Struktur project

```
hand_effects.py          # entry point: python hand_effects.py
handfx/
  app.py                 # loop utama + pengaturan efek
  audio.py               # pemutar musik & efek suara
  camera.py              # pemilihan kamera
  config.py              # semua pengaturan
  gestures.py            # deteksi gestur
  models.py              # unduh model MediaPipe otomatis
  effects/
    common.py            # gambar hati & kilauan
    hearts.py            # efek love
    magic_trail.py       # jejak garis ujung telunjuk
    rain.py              # efek hujan + petir
    disco.py             # efek disko + laser
  assets/
    heart_love.png       # gambar hati untuk efek love (bisa diganti)
models/                  # model MediaPipe (otomatis diunduh)
music/                   # taruh lagu di sini
sounds/                  # efek suara gestur (opsional)
```

## Instalasi

```powershell
pip install -r requirements.txt
```

## Menjalankan

```powershell
python hand_effects.py
```

Atau langsung memakai kamera HP lewat URL (tanpa menu kamera):

```powershell
python hand_effects.py --url http://IP-HP:8080/video
```

Saat jendela **Pilih Kamera** muncul:

| Tombol | Fungsi |
| --- | --- |
| `n` / `p` | kamera berikutnya / sebelumnya |
| `b` | ganti backend (MSMF / DSHOW / AUTO) |
| `f` | ganti format (default / MJPG / YUY2) |
| `r` | ganti resolusi |
| `u` | masukkan URL stream kamera (IP Webcam / DroidCam web) |
| `Enter` | pakai kamera ini |
| `q` | keluar |

Aplikasi otomatis mencoba resolusi lain kalau kamera terbuka tetapi tidak
mengirim gambar. Ini penting untuk DroidCam yang hanya mau resolusi
native **1280x720**.

## Kontrol gestur

| Gestur | Efek |
| --- | --- |
| Jempol ke bawah, jari lain menekuk | Hujan + petir |
| Jempol & telunjuk membentuk love | Hati bertebaran |
| Telunjuk + kelingking (metal) | Disko + laser |
| Dua tangan membentuk love | Love dua tangan |

## Gambar hati efek love

Efek love memakai gambar `handfx/assets/heart_love.png`, bukan lagi hati
pastel yang digambar kode. Untuk menggantinya:

- Ganti file `handfx/assets/heart_love.png` dengan gambar hati lain.
- Latar hitam di pinggir gambar otomatis dibuat transparan (cari bagian
  gelap dari tepi gambar), jadi cukup pakai gambar dengan latar hitam polos.
- Bentuk hati sebaiknya mengisi hampir seluruh gambar supaya hasilnya pas.
- Kalau file gambar hilang, aplikasi tetap jalan dan kembali memakai hati
  pastel bawaan.

## Kontrol keyboard saat berjalan

| Tombol | Fungsi |
| --- | --- |
| `f` | layar penuh |
| `+` / `-` | perbesar / perkecil jendela |
| `c` | ganti kamera |
| `m` | jeda / lanjutkan musik |
| `,` / `.` | lagu sebelumnya / berikutnya |
| `[` / `]` | volume turun / naik |
| `q` | keluar |

## Tampilan kamera

Secara default gambar kamera **tidak dicerminkan**. Kalau mau tampil seperti
cermin (kanan-kiri terbalik), ubah `MIRROR = True` di `handfx/config.py`.

## Musik

- Taruh file `.mp3`, `.ogg`, `.wav`, atau `.flac` di folder `music/`.
- Semua lagu diputar berurutan dan mengulang otomatis.
- File musik dan efek suara tidak disertakan; tambahkan file audio yang
  boleh Anda gunakan ke folder masing-masing.
- Kalau folder kosong, aplikasi tetap berjalan tanpa musik.

## Efek suara gestur (opsional)

Taruh file di folder `sounds/` dengan nama:

- `rain.wav` (atau `thunder.wav` / `hujan.wav`)
- `heart.wav` (atau `love.wav` / `hati.wav`)
- `disco.wav` (atau `metal.wav` / `disko.wav`)

Efek suara diputar sekali saat gestur mulai terdeteksi.

## Kamera HP (Android/iPhone)

### Cara 1: virtual webcam (DroidCam / Iriun)

1. Buka aplikasi **DroidCam** di HP dan biarkan tetap terbuka (jangan
   dikunci atau di-minimize).
2. Jalankan **DroidCam Client** di PC, pastikan statusnya *Connected*.
3. Jalankan `python hand_effects.py`, lalu di menu kamera tekan `n`
   sampai muncul **DroidCam Video** (biasanya kamera index 1).
4. Kalau layar masih kosong, tekan `r` sampai resolusi **1280x720**.
   DroidCam hanya mengirim frame di resolusi native-nya.
5. Kalau masih kosong, coba `b` (ganti backend) atau `f` (format MJPG).

Kalau DroidCam Client menampilkan **Error**, berarti aplikasi DroidCam di
HP sedang tertutup / tidak menerima koneksi. Buka lagi aplikasinya di HP.

### Cara 2: stream URL (lebih stabil, tanpa virtual webcam)

Pakai aplikasi **IP Webcam** di Android:

1. Install **IP Webcam**, buka aplikasinya, scroll ke bawah, tekan
   **Start server**.
2. Catat alamat yang muncul, misalnya `http://IP-HP:8080`.
3. Jalankan:

   ```powershell
   python hand_effects.py --url http://IP-HP:8080/video
   ```

   Atau di menu kamera tekan `u`, lalu tempel URL tersebut.
4. Bisa juga diisi permanen di `handfx/config.py`:

   ```python
   CAMERA_URL = "http://IP-HP:8080/video"
   ```

DroidCam juga punya web stream di `http://IP-HP:4747/video`, tetapi
kualitasnya tidak selalu stabil dan hanya aktif saat DroidCam Client
tidak sedang memakai koneksi.

### Kalau DroidCam tetap tidak muncul

- Update **DroidCam Client** ke versi terbaru, lalu restart PC.
- Install ulang **DroidCam Audio & Video Drivers**.
- Alternatif paling stabil: **IP Webcam** (Cara 2) atau **Iriun Webcam**.

## Catatan MediaPipe

Project ini memakai MediaPipe Tasks API (MediaPipe 1.x). Model
`hand_landmarker.task` dan `selfie_segmenter.tflite` akan diunduh otomatis
ke folder `models/` saat pertama kali dijalankan.
