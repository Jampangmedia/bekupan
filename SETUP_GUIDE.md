# PACKING RECORDING SYSTEM - SETUP & TESTING GUIDE

## ⚡ QUICK START (PHASE 1 - Minggu 1)

### STEP 1: PREPARATION (Hari 1-2)
```
☐ Print barcode labels:
  - 01_START_PACKING.png → Print ~100 lembar
  - 02_STOP_PACKING.png → Print ~100 lembar
  - Gunakan printer biasa + kertas glossy/stiker

☐ Setup area packing:
  - Kamera sudah mounted, testing RTSP di VLC ✓
  - Lighting OK ✓
  - Meja packing siap
  - Letakkan barcode labels di area yang mudah dijangkau pegawai
```

### STEP 2: INSTALL DEPENDENCIES (Hari 3)
```bash
# Buka Command Prompt atau Terminal di PC kamu

# Install Python packages
pip install opencv-python

# Verify installation
python -c "import cv2; print('✅ OpenCV installed')"
```

### STEP 3: CONFIGURE APLIKASI (Hari 3-4)

Edit file `packing_recorder.py`:

```python
# Line 20-21: GANTI IP CAMERA KAMU
RTSP_URL = "rtsp://admin:password@192.168.x.x:554/stream"
# Contoh:
# RTSP_URL = "rtsp://admin:123456@192.168.1.100:554/stream"
# RTSP_URL = "rtsp://192.168.1.100/stream"  (jika tidak ada password)

# Tanyakan ke admin IT / atau cek di manual kamera
```

### STEP 4: TEST KAMERA CONNECTION (Hari 4)

Jalankan script test:
```bash
python packing_recorder.py
```

Output yang diharapkan:
```
============================================================
📦 PACKING RECORDING SYSTEM v1.0
============================================================

✅ Database initialized: packing_records.db
🔌 Connecting to camera: rtsp://admin:password@192.168.1.100:554/stream
✅ Camera connected successfully
🎯 Barcode scanner listener started
   Waiting for barcode scans...
```

**Jika ada ERROR:**
- ❌ "Cannot connect to camera" → Cek RTSP URL / koneksi network
- ❌ "ModuleNotFoundError: cv2" → Run: `pip install opencv-python`

### STEP 5: TEST BARCODE SCANNER (Hari 5)

1. **Jalankan aplikasi:**
```bash
python packing_recorder.py
```

2. **Scan barcode START:**
   - Ambil label `01_START_PACKING.png`
   - Scan dengan Bluprint scanner
   - Expected output:
   ```
   [SCAN] START_PACKING_001 | Time: 14:30:25
   ✅ START barcode detected!
   📝 Input nama pegawai: AHMAD
   🎥 START RECORDING: MANUAL_143025 (Pegawai: AHMAD)
   ```

3. **Scan barcode STOP:**
   - Ambil label `02_STOP_PACKING.png`
   - Scan dengan Bluprint scanner
   - Expected output:
   ```
   [SCAN] STOP_PACKING_001 | Time: 14:30:45
   ✅ STOP barcode detected!
   ⏹️  STOP RECORDING: MANUAL_143025
      Duration: 20.5 seconds
      Saved: recordings/pak_MANUAL_143025_AHMAD_20260101_143025.mp4
   ```

### STEP 6: TEST RESI SCANNING (Hari 6)

Test dengan resi real dari gudang:

1. **Scan resi pertama kali:**
```
[SCAN] JX6707473371 | Time: 14:35:10
📦 Resi detected: JX6707473371 (Scan #1)
   → Resi aktif: JX6707473371
📝 Input nama pegawai: AHMAD
🎥 START RECORDING: JX6707473371 (Pegawai: AHMAD)
```

2. **Pegawai packing biasa** (kamera terekam)

3. **Scan resi lagi (double scan):**
```
[SCAN] JX6707473371 | Time: 14:35:35
📦 Resi detected: JX6707473371 (Scan #2)
   → Resi double scan (STOP trigger)
⏹️  STOP RECORDING: JX6707473371
   Duration: 25.0 seconds
   Saved: recordings/pak_JX6707473371_AHMAD_20260101_143525.mp4
```

### STEP 7: VERIFIKASI DATABASE (Hari 7)

Check file `packing_records.db`:

```bash
# Gunakan SQLite viewer atau query dengan Python:
python << 'EOF'
import sqlite3

conn = sqlite3.connect('packing_records.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM packing_records')

for row in cursor.fetchall():
    print(row)

conn.close()
EOF
```

Expected output:
```
(1, 'JX6707473371', 'AHMAD', '2026-01-01 14:35:10', '2026-01-01 14:35:35', 25, 
 'recordings/pak_JX6707473371_AHMAD_20260101_143525.mp4', 'COMPLETED', '2026-01-01 14:35:36')
```

---

## TROUBLESHOOTING

### ❌ "Cannot connect to camera"
**Solusi:**
1. Ping ke IP camera: `ping 192.168.x.x`
2. Test RTSP URL di VLC:
   - File → Open Network Stream
   - Paste RTSP URL
   - Jika jalan di VLC, copy URL itu ke kode
3. Pastikan username/password benar
4. Restart kamera / check network

### ❌ "Scanner tidak detect"
**Solusi:**
1. Cek apakah scanner USB sudah detected di Device Manager
2. Scan manual ke Notepad dulu, lihat apa yang muncul
3. Jika ada prefix/suffix (contoh: CTRL+D di belakang), sesuaikan code
4. Restart aplikasi

### ❌ "Video tidak tersimpan"
**Solusi:**
1. Check folder `recordings/` - apakah sudah ada?
2. Check disk space - apakah penuh?
3. Check permissions - folder `recordings/` bisa di-write?

### ❌ "Barcode tidak terdeteksi"
**Solusi:**
1. Print kualitas barcode - pastikan jelas & tidak blur
2. Kondisi pencahayaan - pastikan cukup terang
3. Scanner setting - cek apakah perlu calibration

---

## FASE 1 CHECKLIST

Sebelum lanjut ke PHASE 2, pastikan semua ini ✓:

```
☐ Barcode printed & tersedia di area packing
☐ Aplikasi bisa run tanpa error
☐ Kamera connected & terekam dengan baik
☐ Scanner detect & input diterima
☐ Test 10-20 paket recording ✓
☐ Database record tersimpan ✓
☐ Video files tersimpan di folder recordings/ ✓
☐ Pegawai sudah dilatih cara pakai
```

---

## TIMELINE NEXT PHASE

Setelah PHASE 1 sukses (Minggu 2-3):

### PHASE 2: Optimisasi & Training
- Improvement barcode recognition
- Training pegawai
- Real testing 100+ paket

### PHASE 3: Integration & QC
- Integrasi dengan sistem existing
- Training QC sampling
- Go-live

---

## SUPPORT

Jika ada error atau pertanyaan:
1. Screenshot error message
2. Sharing file `packing_records.db` (untuk analysis)
3. Check log terminal

Siap di-update script sesuai feedback lapangan!
