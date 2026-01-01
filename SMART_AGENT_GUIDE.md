# 🤖 SMART AGENT MODE - INSTALLATION & USAGE GUIDE

## Apa itu Smart Agent Mode?

Versi upgrade dari `packing_recorder_v2.py` dengan:

✅ **Auto-recovery** - Automatically reconnect jika camera disconnect  
✅ **Smart logging** - Detailed logs untuk debugging & monitoring  
✅ **Config management** - Edit settings via JSON file (tanpa edit code)  
✅ **Performance monitoring** - Track frame drops, errors, performance  
✅ **Intelligent error handling** - Smart validation & retry logic  
✅ **Database optimization** - Index untuk faster queries  

---

## STEP 1: INSTALL DEPENDENCIES (5 menit)

```bash
pip install opencv-python
```

Itu saja! (PyYAML, logging, json sudah built-in dengan Python)

---

## STEP 2: DOWNLOAD & SETUP FILES

Kamu butuh 2 file:
1. **packing_recorder_agent.py** - Main aplikasi
2. **01_START_PACKING.png & 02_STOP_PACKING.png** - Barcode (sama seperti sebelumnya)

Folder structure:
```
C:\PackingRecorder\
├─ packing_recorder_agent.py
├─ 01_START_PACKING.png
├─ 02_STOP_PACKING.png
├─ config.json (auto-created)
├─ recordings\ (auto-created)
└─ logs\ (auto-created)
```

---

## STEP 3: JALANKAN APLIKASI (FIRST TIME)

Buka Command Prompt:

```bash
cd C:\PackingRecorder
python packing_recorder_agent.py
```

**First run output:**
```
[INFO] PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0
[INFO] Database initialized: packing_records.db
[INFO] Connecting to camera: rtsp://192.168.1.100:554/stream
[ERROR] ❌ Camera connection failed after 3 attempts
```

Ini **EXPECTED**! Karena config masih default. File `config.json` sudah tercreate.

---

## STEP 4: KONFIGURASI (CRITICAL!)

Edit file **config.json** yang auto-created:

**Default (JANGAN PAKAI):**
```json
{
  "rtsp_url": "rtsp://192.168.1.100:554/stream",
  "recordings_folder": "recordings",
  "database_file": "packing_records.db",
  "logs_folder": "logs",
  "camera_timeout": 10,
  "reconnect_attempts": 3,
  "reconnect_delay": 2,
  "max_recording_duration": 1800,
  "resi_prefix": "JX",
  "video_width": 1280,
  "video_height": 720,
  "video_fps": 30,
  "enable_debug": true
}
```

**Ubah bagian ini (sesuai setup kamu):**

### 🔴 PALING PENTING: RTSP_URL

```json
"rtsp_url": "rtsp://192.168.1.100:554/stream"
```

**GANTI DENGAN:**
```json
"rtsp_url": "rtsp://admin:password@192.168.1.100:554/stream"
```

**Format:**
- `rtsp://[username]:[password]@[IP]:[port]/stream`
- Contoh dengan password: `rtsp://admin:123456@192.168.1.50:554/stream`
- Contoh tanpa password: `rtsp://192.168.1.50:554/stream`
- Tanya IT atau cek manual kamera BARDI kamu

### Opsi lain yang bisa di-edit:

```json
{
  "rtsp_url": "GANTI INI!",
  
  "recordings_folder": "recordings",     // Folder simpan video
  "database_file": "packing_records.db", // Database file
  "logs_folder": "logs",                 // Folder log
  
  "reconnect_attempts": 3,   // Retry connect 3x jika disconnect
  "reconnect_delay": 2,      // Tunggu 2 detik sebelum retry
  
  "max_recording_duration": 1800,  // Max 30 menit per video
  "resi_prefix": "JX",             // Format resi (JX + digits)
  
  "video_width": 1280,    // Resolusi video
  "video_height": 720,
  "video_fps": 30,
  
  "enable_debug": true    // Verbose logging (true = debug ON)
}
```

**Save file setelah edit!**

---

## STEP 5: RUN APLIKASI (SECOND TIME)

```bash
python packing_recorder_agent.py
```

**Expected output:**
```
============================================================
PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0
============================================================

[INFO] Database initialized: packing_records.db
[INFO] Connecting to camera: rtsp://admin:password@192.168.1.100:554/stream
[INFO] ✅ Camera connected (attempt 1/3)
[INFO] Camera capture loop started
[INFO] Barcode listener started

============================================================
BARCODE SCANNER LISTENER - SMART AGENT MODE
============================================================

Resi format: JX + digits
============================================================

```

**System siap menunggu input!** 🎉

---

## STEP 6: TEST DENGAN MANUAL INPUT

### Test #1: Scan Resi (Manual)

```
[Ketik] JX1234567890
[Enter]

Output:
[INFO] [SCAN] JX1234567890 (#1) | 13:45:30
[INFO] Resi detected: JX1234567890
[INPUT] Nama pegawai: 
```

### Test #2: Input Nama Pegawai

```
[Ketik] AHMAD
[Enter]

Output:
[INFO] Record created: JX1234567890 | AHMAD (ID: 1)
[INFO] 🎥 START RECORDING: JX1234567890 | Pegawai: AHMAD | File: recordings/pak_JX1234567890_AHMAD_20250101_134530.mp4
[OK] Recording started!
```

### Test #3: Scan Resi Lagi (Double Scan)

Tunggu ~10 detik, terus scan resi yang sama:

```
[Ketik] JX1234567890
[Enter]

Output:
[INFO] [SCAN] JX1234567890 (#2) | 13:45:40
[INFO] [DOUBLE_SCAN] JX1234567890
[INFO] ⏹️  STOP RECORDING: JX1234567890 | Duration: 10.5s | Frames: 315
[INFO] Record updated: ID=1, duration=10.5s
[OK] Video saved!
```

**✅ JIKA OUTPUT SEPERTI INI = SEMUA WORKING!**

---

## STEP 7: PRINT BARCODE & TEST SCAN

1. Print label: **01_START_PACKING.png** & **02_STOP_PACKING.png**
2. Scan dengan Bluprint scanner (sama seperti manual input)
3. System harus detect barcode

**Expected:**
```
[INFO] [SCAN] START_PACKING_001 | 13:46:00
[INVALID] START_PACKING_001 - Invalid prefix
```

Wait... barcode tidak akan match resi format JX! 😅

**Solution:** Edit `config.json` jika mau detect barcode START/STOP:

```json
{
  "resi_prefix": "START"  // untuk test START barcode
}
```

Atau gunakan resi REAL dari gudang untuk testing.

---

## FITUR-FITUR SMART AGENT MODE

### 1. AUTO-RECOVERY

Jika camera disconnect:
```
[WARNING] Camera connect failed (attempt 1/3). Retrying in 2s...
[WARNING] Camera connect failed (attempt 2/3). Retrying in 2s...
[INFO] ✅ Camera connected (attempt 3/3)
```

Automatic reconnect hingga 3x.

### 2. DETAILED LOGGING

Semua event tercatat di `logs/` folder:
```
logs/
├─ packing_recorder_20250101_134530.log
└─ packing_recorder_20250101_140000.log
```

File log bisa di-open dengan Notepad untuk debugging.

### 3. SMART VALIDATION

Input validation untuk resi:
- ✅ Resi harus start dengan JX
- ✅ Resi harus min 10 character
- ✅ Suffix harus numeric
- ❌ Invalid resi → Skip with warning

### 4. PERFORMANCE MONITORING

Setelah recording stop, system log performance:
```
[INFO] Performance - Total: 315, Dropped: 2, Drop rate: 0.63%
```

### 5. DATABASE OPTIMIZATION

Auto-create index untuk faster queries:
```
CREATE INDEX idx_resi ON packing_records(resi)
CREATE INDEX idx_pegawai ON packing_records(pegawai)
CREATE INDEX idx_status ON packing_records(status)
```

---

## TROUBLESHOOTING

### ❌ "Camera connection failed"
**Solusi:**
1. Edit `config.json` - pastikan RTSP_URL benar
2. Test di VLC dulu
3. Cek network connection
4. Cek username/password

### ❌ "Invalid barcode" untuk START/STOP
**Solusi:**
- Barcode START/STOP tidak akan match resi format JX
- Gunakan resi REAL untuk testing (JX + 10 digit)
- Atau ubah `resi_prefix` di config.json

### ❌ "Frame read error" banyak muncul
**Solusi:**
1. Check pencahayaan area packing
2. Check camera quality/resolution
3. Check network latency
4. Reduce `reconnect_delay` di config.json

### ❌ Database error / corrupt
**Solusi:**
1. Delete `packing_records.db`
2. Run aplikasi lagi → auto-recreate
3. Data sebelumnya hilang (penting untuk backup!)

---

## CONFIG REFERENCE

| Parameter | Default | Penjelasan |
|-----------|---------|-----------|
| `rtsp_url` | rtsp://192.168... | IP camera (WAJIB EDIT) |
| `recordings_folder` | recordings | Folder simpan video |
| `database_file` | packing_records.db | Database file |
| `logs_folder` | logs | Folder log |
| `reconnect_attempts` | 3 | Berapa kali retry connect |
| `reconnect_delay` | 2 | Detik antara retry |
| `max_recording_duration` | 1800 | Max durasi video (detik) |
| `resi_prefix` | JX | Prefix resi |
| `video_width` | 1280 | Video width (pixels) |
| `video_height` | 720 | Video height (pixels) |
| `video_fps` | 30 | Frame per second |
| `enable_debug` | true | Enable detailed logging |

---

## MONITORING & MAINTENANCE

### Daily:
- Check aplikasi running
- Monitor `logs/` folder (jika ada error)
- Check disk space (recordings/ folder)

### Weekly:
- Backup `packing_records.db`
- Backup `recordings/` folder
- Review log files untuk patterns

### Monthly:
- Clean old videos (jika storage full)
- Archive database untuk long-term storage
- Check performance metrics dari log

---

## PRODUCTION CHECKLIST

Sebelum full deployment:

- [ ] Config.json sudah benar (RTSP_URL edited)
- [ ] Aplikasi bisa run tanpa error
- [ ] Camera connect sukses
- [ ] Test manual input 10-20x
- [ ] Test dengan barcode scanner
- [ ] Verify video files saved correctly
- [ ] Check database records created
- [ ] Review logs untuk error messages
- [ ] Pegawai training selesai
- [ ] Backup procedure ready

---

## vs v2.0 (Simple Version)

| Feature | v2.0 | Agent v3.0 |
|---------|------|-----------|
| **Core Recording** | ✅ | ✅ |
| **Auto-recovery** | ❌ | ✅ |
| **Config management** | ❌ | ✅ (JSON) |
| **Logging** | Console only | File + Console |
| **Error handling** | Basic | Smart |
| **Performance tracking** | No | Yes |
| **Database optimization** | No | Yes (Index) |

**Recommendation:**
- Start dengan v2.0 jika time-critical
- Upgrade ke Agent v3.0 untuk production stability

---

## NEXT PHASE (Phase 2)

Setelah Agent v3.0 stable:

- Dashboard untuk monitoring (Streamlit)
- API REST untuk integration
- Video player dengan database link
- Report generation (daily/weekly)
- Alert system (email notifications)

---

**Ready? Run `python packing_recorder_agent.py` and enjoy smart recording! 🚀**
