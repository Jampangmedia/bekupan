# 📦 PACKING RECORDING SYSTEM - COMPLETE INSTALLATION PACKAGE

## Instruksi Lengkap untuk Pemasangan di Laptop Kamu

**Estimated Time:** 2-3 jam total (setup + testing)

---

## STAGE 1: PREPARATION (15 menit)

### Step 1.1: Siapkan Folder Utama

Buat folder di `C:\` drive:

```
C:\PackingRecorder\
```

**Cara membuat folder:**
1. Buka File Explorer (Windows Explorer)
2. Klik kanan di `C:` drive
3. Pilih "New Folder" → beri nama "PackingRecorder"
4. Enter

**Folder sudah ready!** ✅

---

### Step 1.2: Download Semua File

Download file-file berikut dan **SIMPAN SEMUA di folder D:\REKAMVIDEOAYZARA\**:

**File aplikasi (WAJIB):**
- [ ] `packing_recorder_main.py` (OpenCV version)
- [ ] `packing_recorder_ffmpeg.py` (FFmpeg version - RECOMMENDED)
- [ ] `check_ffmpeg.py` (pre-flight check)
- [ ] `config.json` (konfigurasi)
- [ ] `RUN_PACKING_RECORDER.bat` (launcher)

**Dokumentasi (untuk referensi):**
- [ ] `QUICK_START.md`
- [ ] `PEGAWAI_GUIDE.md`

**Struktur folder setelah download:**
```
D:\REKAMVIDEOAYZARA\
├─ packing_recorder_main.py        ✅ OpenCV version
├─ packing_recorder_ffmpeg.py      ✅ FFmpeg version (RECOMMENDED)
├─ check_ffmpeg.py                 ✅ Pre-flight check
├─ config.json                     ✅ Konfigurasi
├─ RUN_PACKING_RECORDER.bat        ✅ Launcher
├─ QUICK_START.md                  📖 Referensi
├─ PEGAWAI_GUIDE.md                📖 Referensi
└─ (folder lain auto-create)
```

---

## STAGE 2: INSTALL DEPENDENCIES (10 menit)

### Step 2.1: Buka Command Prompt

**Cara membuka Command Prompt:**
1. Tekan tombol **Windows + R**
2. Ketik: `cmd`
3. Tekan Enter

**Command Prompt terbuka!** ✅

### Step 2.2: Navigate ke Folder PackingRecorder

Di Command Prompt, ketik:

```bash
cd C:\PackingRecorder
```

Tekan Enter.

**Expected output:**
```
C:\PackingRecorder>
```

### Step 2.3: Install OpenCV dan FFmpeg

**Install OpenCV:**
```bash
pip install opencv-python
```

**Install FFmpeg (RECOMMENDED untuk video berkualitas):**
```bash
winget install ffmpeg
```

Atau download dari https://ffmpeg.org/download.html

**Verify FFmpeg:**
```bash
ffmpeg -version
```

**Expected output akhir:**
```
ffmpeg version N-xxxxx-gxxxxxxx Copyright ...
built with gcc ...
```

**OpenCV dan FFmpeg installed!** ✅

---

## STAGE 3: CONFIGURATION (10 menit)

### Step 3.1: Run Pre-Flight Check

Di Command Prompt, ketik:

```bash
python check_ffmpeg.py
```

**Expected output:**
```
============================================================
 SYSTEM PRE-FLIGHT CHECK
============================================================

[1/2] Checking FFmpeg installation...
   ✅ FFmpeg installed
   Version: ffmpeg version N-xxxxx

[2/2] Testing RTSP connection...
   ✅ RTSP connection SUCCESSFUL

============================================================
✅ ALL CHECKS PASSED - System ready for FFmpeg recording!
```

### Step 3.2: STOP Aplikasi

Tekan **Ctrl + C** untuk stop aplikasi.

```
[EXIT] Application terminated
```

### Step 3.3: Edit config.json

File `config.json` sudah tercreate di `C:\PackingRecorder\`

**Cara edit:**
1. Buka File Explorer
2. Navigate ke `C:\PackingRecorder\`
3. Klik kanan pada `config.json`
4. Pilih "Open With" → "Notepad" (atau text editor lain)

**File config.json terbuka!**

### Step 3.4: EDIT RTSP_URL (CRITICAL!)

Cari baris ini:
```json
"rtsp_url": "rtsp://192.168.1.100:554/stream",
```

**GANTI dengan IP camera BARDI kamu:**

**Contoh 1 (dengan password):**
```json
"rtsp_url": "rtsp://admin:123456@192.168.1.50:554/stream",
```

**Contoh 2 (tanpa password):**
```json
"rtsp_url": "rtsp://192.168.1.50:554/stream",
```

**Cari IP camera kamu:**
- Tanya ke IT / admin
- Atau cek manual kamera BARDI
- Atau cek di network settings kamera (admin panel)

### Step 3.5: SAVE File config.json

Setelah edit:
1. Tekan **Ctrl + S** untuk save
2. Close Notepad

**config.json sudah di-update!** ✅

---

## STAGE 4: TEST BASIC CONNECTION (10 menit)

### Step 4.1: Run Aplikasi KEDUA KALI

Kembali ke Command Prompt (C:\PackingRecorder>), ketik:

```bash
python packing_recorder_agent.py
```

Tekan Enter.

### Step 4.2: CHECK Output

**EXPECTED OUTPUT (yang baik):**
```
[INFO] PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0
[INFO] Database initialized: packing_records.db
[INFO] Connecting to camera: rtsp://admin:123456@192.168.1.50:554/stream
[INFO] ✅ Camera connected (attempt 1/3)
[INFO] Camera capture loop started
[INFO] Barcode listener started

============================================================
BARCODE SCANNER LISTENER - SMART AGENT MODE
============================================================

Resi format: JX + digits

============================================================

```

**Jika output seperti ini = CAMERA CONNECTED!** ✅✅✅

**JIKA ADA ERROR:**
```
[ERROR] Camera connection failed after 3 attempts
```

→ IP camera masih salah, cek lagi di config.json

---

## STAGE 5: MANUAL TEST (15 menit)

Aplikasi sekarang waiting for input. **Jangan close Command Prompt!**

### Test 5.1: Input Resi Manual

Ketik resi (format: JX + 10 digit):

```
JX1234567890
```

Tekan Enter.

**Expected output:**
```
[INFO] [SCAN] JX1234567890 (#1) | 13:45:30
[INFO] Resi detected: JX1234567890
[INPUT] Nama pegawai: 
```

### Test 5.2: Input Nama Pegawai

Ketik nama pegawai (contoh):

```
AHMAD
```

Tekan Enter.

**Expected output:**
```
[INFO] Record created: JX1234567890 | AHMAD (ID: 1)
[INFO] 🎥 START RECORDING: JX1234567890 | Pegawai: AHMAD | File: recordings/pak_JX1234567890_AHMAD_20250101_134530.mp4
[OK] Recording started!
```

**Recording dimulai!** ✅

### Test 5.3: Tunggu & Scan Lagi

Tunggu **10 detik** (simulasi packing), terus scan resi yang **SAMA**:

```
JX1234567890
```

Tekan Enter.

**Expected output:**
```
[INFO] [SCAN] JX1234567890 (#2) | 13:45:40
[INFO] [DOUBLE_SCAN] JX1234567890
[INFO] ⏹️  STOP RECORDING: JX1234567890 | Duration: 10.5s | Frames: 315
[INFO] Record updated: ID=1, duration=10.5s
[OK] Video saved!
```

**Video saved!** ✅✅✅

### Test 5.4: Repeat Test

Ulangi test 5.1-5.3 sebanyak **5-10 kali** untuk memastikan semuanya working.

Contoh:
```
JX9999999999
[Enter]
BUDI
[Enter]
(tunggu 10 detik)
JX9999999999
[Enter]
```

---

## STAGE 6: CHECK FILE & DATABASE (10 menit)

### Step 6.1: STOP Aplikasi

Tekan **Ctrl + C** di Command Prompt untuk stop aplikasi.

```
[EXIT] Application terminated
```

### Step 6.2: Check Folder recordings/

1. Buka File Explorer
2. Navigate ke `C:\PackingRecorder\recordings\`
3. Lihat file video yang sudah di-create

**Expected:**
```
recordings/
├─ pak_JX1234567890_AHMAD_20250101_134530.mp4
├─ pak_JX9999999999_BUDI_20250101_134540.mp4
└─ (file lain dari test)
```

**Video files ada!** ✅

### Step 6.3: Check Logs

1. Navigate ke `C:\PackingRecorder\logs\`
2. Buka file log (newest file)
3. Cek isi log untuk verify semua event tercatat

**Expected log content:**
```
[2025-01-01 13:45:30] [INFO] [SCAN] JX1234567890 (#1) | 13:45:30
[2025-01-01 13:45:31] [INFO] Record created: JX1234567890 | AHMAD (ID: 1)
[2025-01-01 13:45:31] [INFO] 🎥 START RECORDING: JX1234567890
...
```

**Logs tercatat!** ✅

### Step 6.4: Check Database

Buka `C:\PackingRecorder\packing_records.db` dengan SQLite viewer atau:

**Opsi 1: Buka dengan Python untuk verify:**

Buka Command Prompt baru, ketik:

```bash
cd C:\PackingRecorder
python
```

Terus ketik:

```python
import sqlite3
conn = sqlite3.connect('packing_records.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM packing_records')
for row in cursor.fetchall():
    print(row)
conn.close()
```

**Expected output:**
```
(1, 'JX1234567890', 'AHMAD', '2025-01-01 13:45:31', '2025-01-01 13:45:40', 10, 'recordings/pak_JX1234567890_AHMAD_20250101_134530.mp4', 'COMPLETED', '2025-01-01 13:45:31')
(2, 'JX9999999999', 'BUDI', '2025-01-01 13:45:41', '2025-01-01 13:45:51', 10, 'recordings/pak_JX9999999999_BUDI_20250101_134541.mp4', 'COMPLETED', '2025-01-01 13:45:41')
```

**Database records ada!** ✅

Type `exit()` untuk keluar dari Python.

---

## STAGE 7: TEST DENGAN BARCODE SCANNER (20 menit)

### Step 7.1: Print Barcode Labels

1. Buka file: `01_START_PACKING.png` di `C:\PackingRecorder\`
2. **Print di printer** (~100 lembar, gunakan kertas glossy kalau ada)
3. Repeat untuk `02_STOP_PACKING.png`

**Barcode labels sudah siap!** ✅

### Step 7.2: Run Aplikasi Lagi

Buka Command Prompt, ketik:

```bash
cd C:\PackingRecorder
python packing_recorder_agent.py
```

Tunggu sampai muncul:
```
============================================================
BARCODE SCANNER LISTENER - SMART AGENT MODE
```

### Step 7.3: Scan dengan Bluprint Scanner

Ambil barcode label yang sudah diprint, **SCAN dengan Bluprint scanner** ke aplikasi.

**Expected:**
```
[INFO] [SCAN] JX1234567890 | 14:00:00
[INFO] Resi detected: JX1234567890
[INPUT] Nama pegawai: 
```

**Barcode terdeteksi!** ✅

### Step 7.4: Input Nama & Selesai

Ketik nama pegawai, tunggu 10 detik, scan resi lagi.

**Sama seperti manual test di STAGE 5.**

---

## STAGE 8: PRODUCTION SETUP (30 menit)

### Step 8.1: Print Barcode Labels (Full)

Print **~200 lembar** barcode labels:
- 100 lembar `01_START_PACKING.png`
- 100 lembar `02_STOP_PACKING.png`

**Gunakan kertas glossy atau stiker untuk hasil lebih baik.**

### Step 8.2: Setup Barcode Labels di Area Packing

1. Letakkan label di area yang mudah dijangkau pegawai
2. Pastikan lighting cukup untuk barcode scanning
3. Jangan geser label positioning setelah testing

**Labels ready!** ✅

### Step 8.3: Prepare Storage

Pastikan disk punya space kosong **min 200GB** untuk video storage.

**Recommended:**
- Check disk space: `Ctrl + Shift + Delete` → Disk Cleanup
- Delete old files jika perlu
- Confirm space available

### Step 8.4: Create Backup Location

Setup backup location untuk:
- `packing_records.db` (daily backup)
- `recordings/` folder (weekly backup)
- `logs/` folder (monthly backup)

**Backup location ready!** ✅

---

## STAGE 9: PEGAWAI TRAINING (30 menit)

### Step 9.1: Print Training Guide

Print file: `PEGAWAI_GUIDE.md`

**Atau print langsung output di bawah:**

```markdown
# PEGAWAI - QUICK REFERENCE

1. SCAN RESI dengan Bluprint scanner
2. INPUT nama pegawai saat diminta
3. PACKING biasa (kamera sedang rekam!)
4. SCAN RESI LAGI (ulang scan yang sama)
5. VIDEO OTOMATIS TERSIMPAN

⚠️  PENTING: SCAN 2x PER RESI!
    Jika lupa scan = video tidak tersimpan!
```

### Step 9.2: Training Semua Pegawai

Jelaskan ke semua pegawai packing:
1. Cara scan barcode (dengan Bluprint scanner)
2. Input nama pegawai saat diminta
3. Packing normal (kamera merekam)
4. Scan resi lagi untuk stop
5. **SCAN 2x = WAJIB!**

### Step 9.3: Practice Session

Minta pegawai practice 10-20x scan & packing sebelum full production.

**Training complete!** ✅

---

## STAGE 10: PRODUCTION LAUNCH (5 menit)

### Step 10.1: Run Aplikasi di Startup

Buat shortcut untuk easy access:

**Cara membuat shortcut batch file:**

1. Buka Notepad
2. Ketik:
```bash
@echo off
cd C:\PackingRecorder
python packing_recorder_agent.py
pause
```

3. Save sebagai: `RUN_PACKING_RECORDER.bat` di `C:\PackingRecorder\`
4. Double-click file ini untuk jalankan aplikasi

### Step 10.2: Start Production

1. Double-click `RUN_PACKING_RECORDER.bat`
2. Aplikasi running & siap untuk scanning
3. Pegawai mulai packing dengan sistem

**PRODUCTION LIVE!** ✅✅✅

---

## DAILY OPERATIONS

### Morning Checklist (5 menit)

```
☐ Double-click RUN_PACKING_RECORDER.bat
☐ Check aplikasi running (window terbuka)
☐ Monitor video files created
☐ Check disk space
```

### After Shift

```
☐ Lihat berapa paket sudah tercatat
☐ Check error di logs/ folder (jika ada)
☐ Backup database (optional daily)
```

### Weekly

```
☐ Backup recordings/ folder
☐ Review performance logs
☐ Check disk space
☐ Clean old videos jika penuh
```

---

## TROUBLESHOOTING

### ❌ "Camera connection failed"

**Solusi:**
1. Buka `config.json`
2. Check RTSP_URL sudah benar
3. Test di VLC dulu: `File → Open Network Stream → paste RTSP_URL`
4. Jika VLC jalan = config.json sudah benar
5. Restart aplikasi

### ❌ "Barcode tidak terdeteksi"

**Solusi:**
1. Print barcode dengan quality CLEAR (jangan blur)
2. Check pencahayaan area packing
3. Test scan di Notepad dulu → lihat apa yang keluar
4. Cek scanner USB connection

### ❌ "Aplikasi error / crash"

**Solusi:**
1. Check log file di `logs/` folder
2. Search "ERROR" di log
3. Screenshot error + share untuk debugging
4. Restart aplikasi

### ❌ "Video tidak tersimpan"

**Solusi:**
1. Pastikan scan 2x dengan benar
2. Check folder `recordings/` → file ada atau tidak?
3. Check database → record tersimpan atau tidak?
4. Jika folder penuh = bersihkan old videos

---

## IMPORTANT NOTES

⚠️ **JANGAN lakukan:**
- ❌ Edit code `packing_recorder_agent.py` (kalau belum paham)
- ❌ Delete folder `recordings/` atau `logs/`
- ❌ Move atau rename aplikasi file
- ❌ Run multiple instance (only 1 running at a time)

✅ **HARUS dilakukan:**
- ✅ Backup database regularly
- ✅ Monitor log files untuk errors
- ✅ Keep disk space ample (min 100GB free)
- ✅ Train pegawai dengan baik

---

## NEXT PHASE (Minggu depan)

Setelah sistem stable 1 minggu:

- [ ] Upgrade dengan dashboard monitoring (Streamlit)
- [ ] Add report generation (daily/weekly)
- [ ] Add alert system (email notifications)
- [ ] Optimize performance berdasarkan metrics

---

## SUPPORT & HELP

**Jika ada masalah:**

1. **Check log file** di `logs/` folder
2. **Screenshot error** message
3. **Try troubleshooting** di section sebelumnya
4. **Contact developer** dengan:
   - Error message (screenshot)
   - Log file content
   - Setup details (IP camera, barcode format, dll)

---

**READY TO INSTALL? LET'S GO! 🚀**

Follow step-by-step dari STAGE 1 sampai STAGE 10.

Estimated total time: **2-3 jam**

Good luck! You've got this! 💪
