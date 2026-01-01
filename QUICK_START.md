# 🚀 QUICK START GUIDE - SIAP LANGSUNG PAKAI

## STEP 1: INSTALL OPENCV (5 menit)

Buka **Command Prompt** atau **Terminal** di laptop kamu:

```bash
pip install opencv-python
```

Tunggu sampai selesai. Jika berhasil akan ada pesan:
```
Successfully installed opencv-python-4.x.x
```

---

## STEP 2: DOWNLOAD FILE APLIKASI (1 menit)

Download file ini:
- **packing_recorder_main.py** (OpenCV version)
- **packing_recorder_ffmpeg.py** (FFmpeg version - RECOMMENDED)
- **check_ffmpeg.py** (pre-flight check)
- **config.json** (konfigurasi)

Letakkan di folder yang sama, contoh:
```
D:\REKAMVIDEOAYZARA\
├─ packing_recorder_main.py       ✅ OpenCV version
├─ packing_recorder_ffmpeg.py     ✅ FFmpeg version (RECOMMENDED)
├─ check_ffmpeg.py                ✅ Pre-flight check
├─ config.json                    ✅ Konfigurasi
├─ RUN_PACKING_RECORDER.bat       ✅ Launcher
└─ recordings\ (auto-created)
```

---

## STEP 3: KONFIGURASI IP CAMERA (2 menit)

**PENTING!** Edit file `config.json`:

1. Buka dengan Notepad / Text Editor
2. Cari baris `rtsp_url`:
```json
"rtsp_url": "rtsp://192.168.1.100:554/stream",
```

3. **GANTI dengan IP camera kamu:**
```json
"rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream",
```

Save file setelah edit!

**Cara dapat IP camera:**
- Cek di admin panel kamera BARDI (biasanya 192.168.1.x)
- Atau tanya ke IT
- Format: rtsp://[username]:[password]@[IP]:[port]/stream

Save file setelah edit!

---

## STEP 4: JALANKAN APLIKASI (30 detik)

**OPSI A: FFmpeg Version (RECOMMENDED)**
```bash
python check_ffmpeg.py
python packing_recorder_ffmpeg.py
```

**OPSI B: OpenCV Version (Fallback)**
```bash
python packing_recorder_main.py
```

**Expected output (harus seperti ini):**
```
============================================================
PACKING RECORDING SYSTEM v2.0
============================================================

[SETUP] Initializing database...
[OK] Database: packing_records.db
[OK] Folder: recordings

[KAMERA] Menghubungkan ke kamera...
[OK] Kamera connected!

[CAPTURE] Camera loop started...

============================================================
BARCODE SCANNER LISTENER ACTIVE
============================================================

Format input:
  - Resi: JX + 10 digit (contoh: JX6707473371)
  - Scan dengan Bluprint scanner
  - Atau ketik manual untuk test

============================================================

```

Jika ada error:
```
[ERROR] Tidak bisa connect ke kamera!
```

→ Berarti IP camera salah. Edit lagi dan restart.

---

## STEP 5: TEST DENGAN MANUAL INPUT (2 menit)

Aplikasi sekarang menunggu input. **JANGAN scan dulu**, ketik manual untuk test:

### Test #1: Scan Resi Dummy
```
[Ketik] JX1234567890
[Enter]

Output:
[SCAN] JX1234567890 | 12:34:56
[INFO] Resi detected: JX1234567890 (Scan #1)
[INPUT] Nama pegawai: 
```

Ketik nama pegawai (contoh):
```
[Ketik] AHMAD
[Enter]

Output:
[START] Recording mulai: JX1234567890 | Pegawai: AHMAD
  File: recordings/pak_JX1234567890_AHMAD_20250101_123456.mp4
  Waktu: 12:34:56
[OK] Recording dimulai!
```

### Test #2: Scan Lagi (Resi yang sama)
Tunggu ~10 detik (simulasi packing), terus ketik resi yang sama:
```
[Ketik] JX1234567890
[Enter]

Output:
[SCAN] JX1234567890 | 12:34:66
[INFO] Resi double scan detected (Scan #2)

[STOP] Recording selesai: JX1234567890
  Durasi: 10.5 detik
  File: recordings/pak_JX1234567890_AHMAD_20250101_123456.mp4
[OK] Database updated!
```

**✅ JIKA OUTPUT SEPERTI INI = BERHASIL!**

---

## STEP 6: WORKFLOW PRODUCTION (FINAL)

> **NOTE:** Sistem v3.0 menggunakan **DOUBLE-SCAN RESI** (bukan barcode START/STOP terpisah)

```
PEGAWAI:
1. Ambil resi JX6707473371
2. [SCAN RESI dengan scanner]
   → Sistem: "Nama pegawai?"
   → Pegawai: "AHMAD"
   → Sistem: "[START] Recording mulai..."
3. Packing biasa (kamera terekam)
4. Selesai, [SCAN RESI YANG SAMA LAGI]
   → Sistem: "[STOP] Recording selesai..."
5. Lanjut resi berikutnya
```

**PENTING:** Scan resi 2x (mulai dan selesai) per paket!

---

## STEP 7: TEST DENGAN BARCODE SCANNER (5 menit)

1. Aplikasi masih running
2. Ambil label **01_START_PACKING.png** (yang sudah diprint)
3. **SCAN dengan Bluprint scanner**
4. Sistem harus detect:
```
[SCAN] START_PACKING_001 | 12:35:00
```

Jika tidak detect:
- ❌ Barcode blur / tidak jelas → print ulang
- ❌ Scanner tidak terhubung → check USB
- ❌ Scanner tidak setting untuk RTSP → cek kabel

---

## WORKFLOW PRODUCTION (FINAL)

Setelah semua tested, workflow-nya gini:

```
PEGAWAI:
1. Ambil resi JX6707473371
2. [SCAN RESI dengan Bluprint scanner]
   → Sistem: "Nama pegawai?"
   → Pegawai: "AHMAD"
   → Sistem: "[START] Recording mulai..."
3. Packing biasa (kamera terekam)
4. Selesai, [SCAN RESI LAGI]
   → Sistem: "[STOP] Recording selesai..."
5. Lanjut resi berikutnya

SYSTEM:
- Database packing_records.db update otomatis
- Video tersimpan di folder recordings/
```

---

## CEK HASIL

Setelah packing selesai, cek:

**Folder recordings/**
```
recordings/
├─ pak_JX6707473371_AHMAD_20250101_143525.mp4
├─ pak_JX6707473372_AHMAD_20250101_143555.mp4
└─ pak_JX6707373_BUDI_20250101_144000.mp4
```

**Database packing_records.db**
```
Record:
- Resi: JX6707473371
- Pegawai: AHMAD
- Durasi: 25 detik
- File: pak_JX6707473371_AHMAD_20250101_143525.mp4
```

**Video file**
- Buka dengan VLC atau Windows Media Player
- Harus clear & visible setiap step packing

---

## ⚠️ TROUBLESHOOTING QUICK FIX

| Problem | Solution |
|---------|----------|
| **[ERROR] Tidak bisa connect ke kamera** | Edit RTSP_URL di code |
| **Barcode tidak detect** | Print barcode dengan quality jelas |
| **Scanner tidak input** | Test scan di Notepad dulu, cek USB |
| **Video file kosong** | Pastikan scan 2x dengan benar |
| **Database tidak update** | Pastikan folder recordings/ ada write permission |

---

## ✅ CHECKLIST SEBELUM GO-LIVE

- [ ] OpenCV installed (pip install opencv-python)
- [ ] RTSP_URL sudah edit dengan IP camera kamu
- [ ] Aplikasi bisa run tanpa error
- [ ] Kamera connected & terekam clear
- [ ] Barcode printed & siap di area packing
- [ ] Test manual input → berhasil
- [ ] Test barcode scanner → terdeteksi
- [ ] Test resi real → video tersimpan
- [ ] Database record created
- [ ] Folder recordings/ ada & punya space

---

## 🎯 SETELAH SEMUA BERES

1. **Organize folder struktur:**
```
C:\PackingRecorder\
├─ packing_recorder_v2.py
├─ packing_records.db (auto-created)
├─ recordings\ (auto-created)
│  └─ pak_*.mp4 (videos)
└─ logs\ (optional, untuk dokumentasi)
```

2. **Backup strategy:**
   - Backup database setiap hari (packing_records.db)
   - Backup video folder setiap minggu

3. **Monitoring:**
   - Check aplikasi berjalan setiap pagi
   - Monitor disk space
   - Clear old videos jika storage penuh

---

## 🆘 STUCK? TRY THIS

1. **Restart aplikasi** (Ctrl+C → run lagi)
2. **Delete packing_records.db** (akan auto-recreate)
3. **Check log di terminal** (error message biasanya jelas)
4. **Screenshot error** (untuk discuss dengan developer)

---

## 🎉 DONE!

Sistem sudah ready dipakai production!

Next step: **Train semua pegawai** cara pakai (lihat PEGAWAI_GUIDE.md)

Good luck! 💪
