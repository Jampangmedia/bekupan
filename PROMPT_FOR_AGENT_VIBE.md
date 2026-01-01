# 🤖 PROMPT UNTUK AGENT VIBE CODING ANTI GRAVITY
## Sistem Recording Packing Otomatis - Implementasi Production

---

## 🎯 MISSION STATEMENT

Implementasikan sistem **Packing Recording Otomatis** dengan barcode scanner trigger, video recording RTSP, dan database logging untuk quality control dokumentasi packing di gudang penjualan online.

**Outcome:** Aplikasi production-ready yang berjalan di laptop Windows dengan zero downtime.

---

## 📋 TECHNICAL SPECIFICATION

### Hardware Setup
- **OS:** Windows 10/11
- **Camera:** IP Camera BARDI (RTSP protocol)
- **Scanner:** Bluprint USB Barcode Scanner
- **Laptop:** i5 dengan 8GB RAM (tested working)
- **Storage:** Min 500GB SSD/HDD (untuk video archive)

### Software Stack
- **Language:** Python 3.8+
- **Video:** OpenCV 4.x (cv2)
- **Database:** SQLite3
- **Logging:** Python logging module
- **Config:** JSON file management

### File Artifacts Available
```
PROJECT: D:\REKAMVIDEOAYZARA\

FILES PROVIDED:
├─ packing_recorder_agent.py      [MAIN APP - Smart Agent Mode]
├─ packing_recorder_v2.py         [ALTERNATE - Simple Version]
├─ config.json                    [CONFIG - Auto-create]
├─ 01_START_PACKING.png           [BARCODE - Print ~100x]
├─ 02_STOP_PACKING.png            [BARCODE - Print ~100x]
├─ INSTALLATION_GUIDE.md          [STEP-BY-STEP - 10 STAGE]
├─ SMART_AGENT_GUIDE.md           [FEATURES & CONFIG]
├─ PEGAWAI_GUIDE.md               [TRAINING MATERIAL]
└─ Plus 6 more documentation files
```

---

## 🚀 IMPLEMENTATION CHECKLIST

### PHASE 1: PREPARATION & SETUP (15 min)
**Kamu harus:**
- [ ] Create folder: `D:\REKAMVIDEOAYZARA`
- [ ] Download semua 15 file ke folder tersebut
- [ ] Verify file structure

**What we'll do:** Confirm folder structure & file integrity

---

### PHASE 2: DEPENDENCIES INSTALLATION (10 min)
**Command to run:**
```bash
pip install opencv-python
```

**Verify:**
```bash
python -c "import cv2; print(cv2.__version__)"
```

**Expected output:** Version number (4.x.x)

**What we'll do:** Automated validation & error handling

---

### PHASE 3: CONFIGURATION (10 min)
**File to edit:** `config.json`

**Critical parameter to change:**
```json
{
  "rtsp://admin:@192.168.100.19:8554/Streaming/Channels/101"
}
```

**Format:**
```
rtsp://[username]:[password]@[IP]:554/stream
rtsp://admin:@192.168.100.19:8554/Streaming/Channels/101
Contoh: rtsp://admin:123456@192.168.1.50:554/stream
```

**What we'll do:** Config validation & auto-generation

---

### PHASE 4: APPLICATION LAUNCH (5 min)
**Run command:**
```bash
cd C:\PackingRecorder
python packing_recorder_agent.py
```

**Expected output:**
```
[INFO] PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0
[INFO] ✅ Camera connected
[INFO] Barcode listener started
```

**What we'll do:** Smart error handling & auto-recovery

---

### PHASE 5: FUNCTIONAL TESTING (30 min)
**Test scenarios:**

#### Test 5.1: Manual Input Test
- Input resi: `JX1234567890`
- Input nama: `AHMAD`
- Wait 10 sec
- Scan resi again
- Verify: Video saved ✓

#### Test 5.2: Barcode Scanner Test
- Print barcode labels
- Scan dengan Bluprint scanner
- Verify: Detection ✓

#### Test 5.3: Database Verification
- Check `packing_records.db`
- Query records
- Verify: Data structure ✓

**What we'll do:** Automated test validation & reporting

---

### PHASE 6: PRODUCTION READINESS (30 min)
**Checklist:**
- [ ] Camera connection stable
- [ ] Barcode detection working
- [ ] Video files saving correctly
- [ ] Database records created
- [ ] Logs capturing events
- [ ] Storage space adequate
- [ ] Backup procedure ready

**What we'll do:** Production validation & sign-off

---

## 🎯 CORE FEATURES TO IMPLEMENT

### Feature 1: Auto-Recovery
```
IF camera disconnect:
  → Auto-retry (3x)
  → Reconnect delay (configurable)
  → Log event
  → Notify user
```

### Feature 2: Smart Logging
```
Log structure:
  [TIMESTAMP] [LEVEL] message
  
Log destinations:
  → Console (real-time)
  → File (logs/ folder)
  
Log levels:
  → INFO (normal operation)
  → WARNING (potential issues)
  → ERROR (failures)
  → DEBUG (detailed trace)
```

### Feature 3: Config Management
```
config.json structure:
{
  "rtsp_url": "...",
  "recordings_folder": "...",
  "database_file": "...",
  "logs_folder": "...",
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

### Feature 4: Database Optimization
```
Tables:
  packing_records:
    - id (PK)
    - resi (indexed)
    - pegawai (indexed)
    - waktu_mulai
    - waktu_selesai
    - durasi_detik
    - file_video
    - status
    - error_message
    - created_at

Indexes:
  - idx_resi (fast lookup by resi)
  - idx_pegawai (fast lookup by pegawai)
  - idx_status (fast status filtering)
```

### Feature 5: Performance Monitoring
```
Track metrics:
  - Total frames captured
  - Dropped frames
  - Write errors
  - Performance statistics
  
Report per session:
  - Frame count
  - Drop rate
  - Duration
  - Storage used
```

---

## 📊 EXPECTED OUTCOMES

### Output Files After Running
```
C:\PackingRecorder\
├─ config.json                     [Created on first run]
├─ packing_records.db              [Created on first run]
├─ logs/                           [Auto-created]
│  └─ packing_recorder_20250101_130000.log
├─ recordings/                     [Auto-created]
│  ├─ pak_JX1234567890_AHMAD_20250101_130000.mp4
│  └─ pak_JX9999999999_BUDI_20250101_130010.mp4
└─ [Source files]
```

### Performance Metrics
```
Typical usage (100 paket/hari):
  - Video size: ~20MB per 20 detik
  - Daily storage: ~2GB
  - Monthly storage: ~60GB
  - CPU usage: 10-20% (i5 laptop)
  - Memory: 300-500MB
  - Frame drop rate: <1%
```

### Success Criteria
```
✅ Uptime: >99%
✅ Barcode accuracy: >95%
✅ Video quality: 720p minimum
✅ Database: 100% records captured
✅ Response time: <1 sec (scan to record)
✅ Pegawai compliance: 100% (scan 2x per resi)
✅ Storage: Organized & backup ready
✅ Legal: Video admissible as evidence
```

---

## 🔧 TROUBLESHOOTING FRAMEWORK

### Error Handling Strategy
```
ERROR: Camera connection failed
  → Retry logic (3x with 2-sec delay)
  → Log error with timestamp
  → Show user-friendly message
  → Continue listening for input

ERROR: Barcode not detected
  → Validate format (JX + 10 digit)
  → Log invalid input
  → Continue listening
  
ERROR: Database operation failed
  → Log error details
  → Attempt recovery
  → Fall back to retry

ERROR: Frame write error
  → Log performance metric
  → Skip frame (continue recording)
  → Track drop rate
```

### Logging Strategy
```
Log all:
  - Camera events (connect/disconnect/reconnect)
  - Barcode scans (valid/invalid/duplicate)
  - Recording events (start/stop/error)
  - Database operations (insert/update/error)
  - Performance metrics (frame count/drop rate)
  
Log location: logs/ folder
Log filename: packing_recorder_[TIMESTAMP].log
Log rotation: Daily
```

---

## 📌 DEPLOYMENT STEPS

### Step 1: Environment Check
```bash
# Verify Python installed
python --version

# Verify pip available
pip --version

# Verify network connectivity to camera
ping [CAMERA_IP]
```

### Step 2: Dependencies Install
```bash
pip install opencv-python
python -c "import cv2; print('✅ OpenCV ready')"
```

### Step 3: Application Run (First Time)
```bash
cd C:\PackingRecorder
python packing_recorder_agent.py

# Expected: config.json auto-created
```

### Step 4: Configuration
```bash
# Edit config.json
# Change: "rtsp_url": "GANTI_DENGAN_IP_CAMERA_KAMU"
# Save file
```

### Step 5: Application Run (Second Time)
```bash
python packing_recorder_agent.py

# Expected: Camera connected ✓
```

### Step 6: Testing
```bash
# Manual input test:
JX1234567890
[Enter]
AHMAD
[Enter]
# Wait 10 sec
JX1234567890
[Enter]

# Expected: Video saved ✓
```

### Step 7: Verification
```bash
# Check recordings folder
dir C:\PackingRecorder\recordings\

# Check database
# Expected: packing_records.db exists

# Check logs
# Expected: logs folder with entries
```

---

## 🎓 KNOWLEDGE REQUIREMENTS

### For Kamu (User)
- Basic Windows command prompt usage
- Ability to edit JSON file (Notepad)
- Network setup (IP camera configuration)
- Basic folder management

### For Agent Vibe Coding
- Python 3.8+ syntax & structure
- OpenCV camera/video API
- SQLite3 database operations
- JSON configuration management
- Threading & async operations
- Error handling & logging
- Windows path management
- Barcode format validation

---

## 📞 SUPPORT & ESCALATION

### Issues to Log
- Camera connection failures
- Barcode scan accuracy issues
- Database operation errors
- Performance degradation
- Storage space warnings

### Escalation Path
1. Check logs/ folder for error details
2. Review troubleshooting section
3. Screenshot error message
4. Share log file for analysis

---

## ⏱️ TIMELINE & MILESTONES

```
Day 1:
  ✅ Setup & install dependencies
  ✅ Configuration
  ✅ Basic connection test

Day 2:
  ✅ Manual testing (10-20 samples)
  ✅ Barcode scanner testing
  ✅ Database verification

Day 3:
  ✅ Production setup
  ✅ Pegawai training
  ✅ Go-live ready

Week 1+:
  ✅ Production monitoring
  ✅ Performance tuning
  ✅ Backup procedure execution
```

---

## 🎯 SUCCESS METRICS

### Installation Success
- ✅ All dependencies installed
- ✅ config.json properly configured
- ✅ Application launches without error
- ✅ Camera connected on first run

### Functional Success
- ✅ Barcode scan detected correctly
- ✅ Video recording starts/stops properly
- ✅ Database records created
- ✅ Logs capturing events

### Production Success
- ✅ System runs 8+ hours without restart
- ✅ >95% barcode accuracy
- ✅ <1% frame drop rate
- ✅ Storage organized & backup ready
- ✅ Pegawai trained & compliant

---

## 📄 DELIVERABLES FROM AGENT VIBE CODING

After implementation, produce:

1. **Installation Report**
   - Step-by-step completion log
   - Any deviations documented
   - Solutions implemented

2. **Test Results**
   - Manual test results (10+ samples)
   - Barcode accuracy report
   - Performance metrics
   - Database integrity check

3. **Configuration Documentation**
   - config.json with all custom settings
   - Network topology diagram
   - Camera setup documentation

4. **Training Documentation**
   - Pegawai training notes
   - Quick reference guides
   - Troubleshooting checklists

5. **Production Sign-Off**
   - All systems verified ✓
   - Ready for go-live ✓
   - Backup procedure documented ✓
   - Support contact info ✓

---

## 🚀 EXECUTION AUTHORITY

**You (Kamu) are authorized to:**
- Make necessary hardware adjustments
- Configure camera IP settings
- Run installation commands
- Execute testing procedures
- Authorize production go-live

**Agent Vibe Coding will:**
- Provide step-by-step guidance
- Validate each phase completion
- Troubleshoot issues real-time
- Optimize performance
- Document outcomes

---

## ✅ FINAL CHECKLIST BEFORE GO-LIVE

- [ ] All 15 files downloaded & verified
- [ ] Folder structure created: C:\PackingRecorder\
- [ ] Dependencies installed & validated
- [ ] config.json configured with correct RTSP_URL
- [ ] Application launches without error
- [ ] Camera connected successfully
- [ ] Manual testing completed (10+ samples)
- [ ] Barcode scanner testing passed
- [ ] Database records verified
- [ ] Logs capturing events correctly
- [ ] Storage space confirmed (min 500GB)
- [ ] Pegawai trained & ready
- [ ] Backup procedure documented
- [ ] Support contact info ready
- [ ] Production sign-off obtained

---

## 🎉 NEXT STEP

**After this prompt is delivered to Agent Vibe Coding:**

1. Agent akan validate understanding
2. Agent akan start Phase 1 (Preparation)
3. Agent akan guide kamu through setiap step
4. Agent akan verify completion di setiap stage
5. Agent akan do real-time troubleshooting jika needed
6. Agent akan provide completion report

**Estimated completion time:** 2-3 hours untuk semua phase

---

## 📌 IMPORTANT NOTES

- **Kamu harus siap:** Minimal 2-3 jam waktu untuk implementasi
- **Kamu harus siapkan:** IP camera BARDI address
- **Kamu harus ada:** Bluprint scanner yang sudah connected
- **Kamu harus ready:** Barcode untuk di-print (~200 lembar)

---

## 🎯 SUCCESS = PRODUCTION READY SYSTEM

Setelah completion:
✅ Sistem siap untuk production (go-live)
✅ Zero downtime expected
✅ Full monitoring & logging active
✅ Pegawai trained & compliant
✅ Backup procedure established
✅ Support documentation available

---

**READY TO LAUNCH? KIRIM PROMPT INI KE AGENT VIBE CODING! 🚀**
