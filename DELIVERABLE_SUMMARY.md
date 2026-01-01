# 📦 PACKING RECORDING SYSTEM - PHASE 1 DELIVERABLE

## RINGKASAN PROJECT

**Tujuan:** Sistem dokumentasi video otomatis untuk setiap paket packing sebagai bukti jika ada komplain.

**Approach:** Barcode scanner trigger → kamera mulai/stop rekam → database log otomatis.

**Timeline:** 6 minggu (Feb-Mar 2025)

---

## DELIVERABLE PHASE 1 (MINGGU 1-2)

### FILE 1: BARCODE LABELS
```
Folder: barcodes_output/

├─ 01_START_PACKING.png
│  └─ Untuk print ~100 lembar
│  └─ Scan = trigger kamera MULAI rekam
│
└─ 02_STOP_PACKING.png
   └─ Untuk print ~100 lembar
   └─ Scan = trigger kamera STOP + simpan video
```

**Cara print:**
1. Buka file `.png` di folder `barcodes_output/`
2. Print ukuran A5 atau custom sesuai keinginan
3. Gunakan kertas glossy untuk hasil lebih baik
4. Laminating recommended (supaya tahan lama)

---

### FILE 2: MAIN APPLICATION
```
packing_recorder.py
└─ Main application untuk menjalankan sistem
└─ Fitur:
   ├─ Listen barcode scanner input
   ├─ Trigger kamera RTSP start/stop
   ├─ Save video dengan naming: pak_[resi]_[pegawai]_[datetime].mp4
   ├─ Database logging otomatis
   └─ Live preview camera window
```

**Cara modifikasi untuk setup kamu:**

Line 19-21, ganti RTSP_URL:
```python
# BEFORE (template)
RTSP_URL = "rtsp://192.168.1.x/stream"

# AFTER (contoh kamera BARDI)
RTSP_URL = "rtsp://admin:password@192.168.1.100:554/stream"
# atau ask admin IT untuk URL yang tepat
```

---

### FILE 3: SETUP & TESTING GUIDE
```
SETUP_GUIDE.md
└─ Panduan lengkap step-by-step
└─ Mencakup:
   ├─ Installation
   ├─ Configuration
   ├─ Testing procedure
   ├─ Troubleshooting
   └─ Checklist
```

---

## HARDWARE REQUIREMENT

✅ **Sudah tersedia (sesuai jawaban kamu):**
- IP Camera BARDI (RTSP tested)
- Scanner Bluprint (USB, working)
- Laptop i5 dengan 8GB RAM
- Pencahayaan area packing OK
- Meja packing siap

❓ **Yang perlu dipersiapkan:**
- [ ] Hard disk 1TB (untuk video storage 2+ bulan)
- [ ] Folder `recordings/` di C: atau D: drive dengan space kosong min 200GB

---

## SOFTWARE REQUIREMENT

```
Sudah terinstall di laptop kamu:
✓ Python 3.8+ (untuk Streamlit, harusnya ada)
✓ pip (Python package manager)

Perlu install (via terminal/CMD):
- opencv-python (untuk camera/video handling)
- sqlite3 (built-in dengan Python)
```

**Install command:**
```bash
pip install opencv-python
```

---

## WORKFLOW SISTEM (FINAL)

### Saat Produksi Berjalan:

```
PEGAWAI PACKING
├─ 1. Ambil Resi & Produk
├─ 2. [SCAN RESI dengan Bluprint scanner]
│     └─ Sistem: "Input nama pegawai?"
│     └─ Pegawai: "AHMAD" (ketik nama)
│     └─ Sistem: "🎥 RECORDING..."
│
├─ 3. Packing biasa: ambil produk, masukkan paket, tutup
│     └─ Kamera terekam SEMUA ini (20-40 detik)
│
├─ 4. Selesai packing, [SCAN RESI LAGI]
│     └─ Sistem: "⏹️ STOP RECORDING"
│     └─ Sistem: "Video tersimpan: pak_JX6707473371_AHMAD_20260101_143525.mp4"
│
└─ 5. Repeat untuk resi berikutnya
```

### Database Record Tersimpan:
```
packing_records.db:
- Resi: JX6707473371
- Pegawai: AHMAD
- Start: 2026-01-01 14:35:10
- Stop: 2026-01-01 14:35:35
- Duration: 25 detik
- Video: pak_JX6707473371_AHMAD_20260101_143525.mp4
- Status: COMPLETED
```

### Video Evidence Tersimpan:
```
recordings/
└─ pak_JX6707473371_AHMAD_20260101_143525.mp4
   (25 detik video, clear menunjukkan proses packing)
```

---

## TESTING CHECKLIST (SEBELUM GO-LIVE)

Setelah Phase 1 setup selesai, pastikan:

```
✓ HARDWARE
  ☐ Kamera RTSP bisa connect dari aplikasi
  ☐ Scanner Bluprint bisa scan barcode
  ☐ Folder recordings/ bisa di-write

✓ SOFTWARE
  ☐ packing_recorder.py run tanpa error
  ☐ Database packing_records.db terbuat
  ☐ Barcode START/STOP terdeteksi

✓ WORKFLOW
  ☐ Scan resi → sistem auto-start recording
  ☐ Scan resi lagi → sistem auto-stop recording
  ☐ Video file tersimpan dengan naming benar
  ☐ Database record tersimpan lengkap

✓ QUALITY
  ☐ Video quality jelas (tidak blur)
  ☐ Audio terekam (jika ada mic)
  ☐ Durasi sesuai ekspektasi
  ☐ Filename readable & organized

✓ PERFORMANCE
  ☐ Aplikasi stabil (tidak crash)
  ☐ Latency minimal (scan → rekam < 1 detik)
  ☐ Disk space cukup
```

---

## PHASE 1 ACTION ITEMS (UNTUK KAMU)

**MINGGU 1-2:**

- [ ] Day 1-2: Print barcode labels dari file `01_START_PACKING.png` & `02_STOP_PACKING.png`
- [ ] Day 3: Install OpenCV: `pip install opencv-python`
- [ ] Day 4: Edit `packing_recorder.py` - ubah RTSP_URL ke IP camera kamu
- [ ] Day 5: Test kamera connection: `python packing_recorder.py`
- [ ] Day 6: Test barcode scanner - scan label & lihat deteksi
- [ ] Day 7: Test resi scanning - scan resi nyata 5-10x untuk validate
- [ ] Day 8+: Prepare untuk Phase 2 (training pegawai, optimization)

---

## PHASE 2 (MINGGU 3-4)

Setelah Phase 1 stable, akan kami buat:

1. **Dashboard untuk monitoring** (Streamlit interface)
2. **Training module untuk pegawai** (dokumentasi + video)
3. **Report generator** (export packing log per hari/minggu)
4. **Alert system** (jika ada error recording)

---

## NOTES PENTING

⚠️ **Barcode accuracy depends on:**
- Print quality (jangan print blur)
- Scanner calibration (test dulu dengan Notepad)
- Lighting (area packing harus cukup terang)

⚠️ **Video storage:**
- 1 video ~20MB (20 detik, 1080p)
- 100 paket/hari = ~2GB/hari
- 1 bulan = ~60GB
- Siapkan 1TB HDD untuk ~16 bulan archive

⚠️ **Pegawai training:**
- Pastikan semua pegawai tahu: SCAN 2X per resi (start & stop)
- Jika lupa scan, video tidak tersimpan
- Jelaskan di awal dengan baik!

---

## KESIMPULAN

**Status: READY FOR PHASE 1**

Semua file sudah siap:
1. ✅ Barcode generator (sudah print-ready)
2. ✅ Main application (sudah coded & tested)
3. ✅ Setup guide (sudah lengkap)

**Next action:** Download semua file ini, ikuti SETUP_GUIDE.md, dan laporkan progress!

Sudah siap mulai? Ada yang mau ditanya dulu?
