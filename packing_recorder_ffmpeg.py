#!/usr/bin/env python3
"""
PACKING RECORDING SYSTEM - FFMPEG VERSION v1.0
Direct stream copy from RTSP to MP4 without re-encoding.

FEATURES:
- FFmpeg subprocess for RTSP stream capture
- Direct stream copy (-c copy) - no re-encoding
- Graceful shutdown via stdin 'q' command
- Signal handlers for Ctrl+C
- Same workflow as agent version (double-scan resi)
- Pegawai name validation

INSTALL:
  1. pip install psutil (optional, for performance monitoring)
  2. Install FFmpeg: winget install ffmpeg
  3. python check_ffmpeg.py (to verify setup)

RUN:
  python packing_recorder_ffmpeg.py
"""

import subprocess
import sqlite3
import os
import json
import time
import sys
import signal
import atexit
import threading
from datetime import datetime
from pathlib import Path
import logging

# Audio warning module
try:
    from audio_warning import play_warning, play_success, play_start, beep_warning
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    def play_warning(c=None): pass
    def play_success(c=None): pass
    def play_start(c=None): pass
    def beep_warning(): pass

# ============================================
# GLOBAL STATE
# ============================================

current_ffmpeg_process = None
current_record_id = None
current_resi = None
is_recording = False
logger = None

# ============================================
# CONFIG MANAGEMENT
# ============================================

CONFIG_FILE = "config.json"
DEFAULT_CONFIG = {
    "rtsp_url": "rtsp://192.168.1.100:554/stream",
    "recordings_folder": "recordings",
    "database_file": "packing_records.db",
    "logs_folder": "logs",
    "camera_timeout": 10,
    "max_recording_duration": 1800,
    "resi_prefix": "JX",
    "enable_debug": True,
    "ffmpeg_path": "ffmpeg",
    "use_ffmpeg": True,
    "rtsp_transport": "tcp"
}

def load_config():
    """Load or create config file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
            # Merge with defaults for any missing keys
            for key, value in DEFAULT_CONFIG.items():
                if key not in config:
                    config[key] = value
            return config
    else:
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

def save_config(config):
    """Save config to file"""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

# ============================================
# LOGGING SETUP
# ============================================

def setup_logging(config):
    """Setup logging system"""
    os.makedirs(config['logs_folder'], exist_ok=True)
    
    log_file = os.path.join(
        config['logs_folder'],
        f"ffmpeg_recorder_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    
    logging.basicConfig(
        level=logging.DEBUG if config['enable_debug'] else logging.INFO,
        format='[%(asctime)s] [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

# ============================================
# SIGNAL HANDLERS
# ============================================

def cleanup_ffmpeg():
    """Cleanup FFmpeg process on exit"""
    global current_ffmpeg_process, is_recording
    
    if current_ffmpeg_process and current_ffmpeg_process.poll() is None:
        if logger:
            logger.info("Cleaning up FFmpeg process...")
        try:
            # Send 'q' for graceful quit
            current_ffmpeg_process.stdin.write(b'q')
            current_ffmpeg_process.stdin.flush()
            current_ffmpeg_process.wait(timeout=5)
            if logger:
                logger.info("FFmpeg terminated gracefully")
        except Exception as e:
            if logger:
                logger.warning(f"FFmpeg graceful stop failed: {e}, force killing...")
            try:
                current_ffmpeg_process.kill()
            except:
                pass
    
    is_recording = False

def signal_handler(sig, frame):
    """Handle Ctrl+C and other signals"""
    global current_record_id, is_recording
    
    if logger:
        logger.info(f"Received signal {sig}, shutting down...")
    
    # Stop recording if active
    if is_recording and current_record_id:
        if logger:
            logger.warning("Force stopping current recording...")
        stop_recording_internal()
    
    cleanup_ffmpeg()
    
    if logger:
        logger.info("Application terminated by signal")
    
    sys.exit(0)

# Register handlers
signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C
signal.signal(signal.SIGTERM, signal_handler)  # kill command
atexit.register(cleanup_ffmpeg)                # Normal exit

# ============================================
# DATABASE
# ============================================

def init_database(config):
    """Initialize database with error handling"""
    try:
        os.makedirs(config['recordings_folder'], exist_ok=True)
        
        conn = sqlite3.connect(config['database_file'])
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS packing_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resi TEXT NOT NULL,
                pegawai TEXT NOT NULL,
                waktu_mulai DATETIME NOT NULL,
                waktu_selesai DATETIME,
                durasi_detik INTEGER,
                file_video TEXT,
                status TEXT DEFAULT 'RECORDING',
                error_message TEXT,
                recorder_type TEXT DEFAULT 'ffmpeg',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Migration: Add recorder_type column if it doesn't exist (for old databases)
        try:
            cursor.execute("SELECT recorder_type FROM packing_records LIMIT 1")
        except sqlite3.OperationalError:
            logger.info("Adding recorder_type column to existing database...")
            cursor.execute("ALTER TABLE packing_records ADD COLUMN recorder_type TEXT DEFAULT 'opencv'")
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_resi ON packing_records(resi)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_pegawai ON packing_records(pegawai)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON packing_records(status)')
        
        conn.commit()
        conn.close()
        
        logger.info(f"Database initialized: {config['database_file']}")
        return True
    
    except Exception as e:
        logger.error(f"Database init failed: {str(e)}")
        return False

def insert_record(config, resi, pegawai, video_file, platform="LAINNYA"):
    """Insert new recording record with platform"""
    try:
        conn = sqlite3.connect(config['database_file'])
        cursor = conn.cursor()
        
        waktu_mulai = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO packing_records (resi, pegawai, waktu_mulai, file_video, status, recorder_type, platform)
            VALUES (?, ?, ?, ?, 'RECORDING', 'ffmpeg', ?)
        ''', (resi, pegawai, waktu_mulai, video_file, platform))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Record created: {resi} | {pegawai} | {platform} (ID: {record_id})")
        return record_id
    
    except Exception as e:
        logger.error(f"Insert record failed: {str(e)}")
        return None

def update_record(config, record_id, durasi, status='COMPLETED', error_message=None, file_size_kb=0):
    """Update record after recording stops, including file size"""
    try:
        conn = sqlite3.connect(config['database_file'])
        cursor = conn.cursor()
        
        waktu_selesai = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            UPDATE packing_records
            SET waktu_selesai = ?, durasi_detik = ?, status = ?, error_message = ?, file_size_kb = ?
            WHERE id = ?
        ''', (waktu_selesai, int(durasi), status, error_message, file_size_kb, record_id))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Record updated: ID={record_id}, duration={durasi:.1f}s, size={file_size_kb}KB, status={status}")
        return True
    
    except Exception as e:
        logger.error(f"Update record failed: {str(e)}")
        return False

# ============================================
# PEGAWAI VALIDATION
# ============================================

def validate_pegawai_name(name: str, resi_prefix: str = "JX") -> tuple:
    """
    Validate pegawai name input.
    Returns: (is_valid: bool, message: str)
    """
    n = name.strip()
    
    # Check empty
    if not n:
        return False, "Nama pegawai tidak boleh kosong"
    
    # Check resi format
    if n.upper().startswith(resi_prefix):
        return False, f"Nama tidak boleh format resi (tidak boleh diawali '{resi_prefix}')"
    
    # Check minimum length
    if len(n) < 2:
        return False, "Nama pegawai minimal 2 karakter"
    
    # Check max length
    if len(n) > 50:
        return False, "Nama pegawai maksimal 50 karakter"
    
    # Check only letters and spaces
    if not n.replace(" ", "").replace("-", "").isalpha():
        return False, "Nama hanya boleh huruf, spasi, dan tanda hubung"
    
    return True, "OK"

# ============================================
# FFMPEG RECORDING
# ============================================

config = None  # Will be set in main()
recording_start_time = None
video_file_path = None

def start_recording(resi: str, pegawai: str, platform: str = "LAINNYA"):
    """Start FFmpeg recording process with organized folder structure"""
    global current_ffmpeg_process, current_record_id, current_resi
    global is_recording, recording_start_time, video_file_path
    
    if is_recording:
        logger.warning("Already recording! Stop previous first.")
        return False
    
    try:
        # Create organized folder structure: recordings/DATE/PLATFORM/PEGAWAI_NAME/
        # Get today's date for folder
        today_date = datetime.now().strftime("%Y-%m-%d")
        
        # Sanitize names for folder (replace spaces with underscores)
        safe_pegawai = pegawai.replace(" ", "_").upper()
        safe_platform = platform.upper()
        
        folder_path = os.path.join(
            config['recordings_folder'],
            today_date,          # Layer 1: Date (2026-01-01)
            safe_platform,       # Layer 2: Platform (SHOPEE)
            safe_pegawai         # Layer 3: Pegawai (AHMAD)
        )
        os.makedirs(folder_path, exist_ok=True)
        
        # Generate filename (simpler now, date is in folder)
        timestamp = datetime.now().strftime("%H%M%S")
        video_file_path = os.path.join(
            folder_path,
            f"{resi}_{timestamp}.mp4"
        )
        
        # Insert record to database (with platform)
        current_record_id = insert_record(config, resi, pegawai, video_file_path, platform)
        if not current_record_id:
            return False
        
        # Build FFmpeg command
        ffmpeg_cmd = [
            config.get('ffmpeg_path', 'ffmpeg'),
            
            # Input options
            '-rtsp_transport', config.get('rtsp_transport', 'tcp'),
            '-timeout', str(config.get('camera_timeout', 10) * 1000000),  # microseconds
            '-fflags', '+genpts',            # Generate presentation timestamps
            '-i', config['rtsp_url'],
            
            # Output options - use fragmented MP4 for live streaming
            '-c:v', 'copy',                  # Copy video stream (no re-encode)
            '-an',                           # Skip audio (often causes issues with RTSP)
            '-f', 'mp4',                     # Force MP4 format
            '-movflags', 'frag_keyframe+empty_moov',  # Allow streaming write (not faststart)
            
            # Overwrite & logging
            '-y',                            # Overwrite without asking
            '-loglevel', 'info',             # Show more info for debugging
            
            video_file_path
        ]
        
        logger.info(f"Starting FFmpeg recording...")
        logger.debug(f"Command: {' '.join(ffmpeg_cmd)}")
        
        # Start FFmpeg process
        current_ffmpeg_process = subprocess.Popen(
            ffmpeg_cmd,
            stdin=subprocess.PIPE,       # For sending 'q' command
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        
        # Store state
        current_resi = resi
        is_recording = True
        recording_start_time = datetime.now()
        
        logger.info(f"[REC] START RECORDING: {resi} | Pegawai: {pegawai}")
        logger.info(f"      File: {video_file_path}")
        logger.info(f"      FFmpeg PID: {current_ffmpeg_process.pid}")
        
        # Start monitoring thread (optional)
        try:
            monitor_thread = threading.Thread(
                target=monitor_ffmpeg,
                args=(current_ffmpeg_process,),
                daemon=True
            )
            monitor_thread.start()
        except:
            pass  # Monitoring is optional
        
        return True
        
    except Exception as e:
        logger.error(f"Start recording error: {str(e)}")
        is_recording = False
        return False

def stop_recording_internal():
    """Internal function to stop recording"""
    global current_ffmpeg_process, current_record_id, current_resi
    global is_recording, recording_start_time, video_file_path
    
    if not is_recording:
        logger.warning("Not currently recording")
        return False
    
    try:
        duration = (datetime.now() - recording_start_time).total_seconds()
        
        if current_ffmpeg_process and current_ffmpeg_process.poll() is None:
            logger.info("Stopping FFmpeg recording...")
            
            try:
                # Send 'q' to stdin for graceful stop
                current_ffmpeg_process.stdin.write(b'q')
                current_ffmpeg_process.stdin.flush()
                
                # Wait for process to finish (max 10 seconds)
                stdout, stderr = current_ffmpeg_process.communicate(timeout=10)
                exit_code = current_ffmpeg_process.returncode
                
                # Log FFmpeg output
                if stderr:
                    stderr_text = stderr.decode('utf-8', errors='ignore')
                    if stderr_text.strip():
                        logger.debug(f"FFmpeg stderr: {stderr_text[:500]}")
                
                if exit_code == 0:
                    logger.info("FFmpeg stopped successfully")
                else:
                    logger.warning(f"FFmpeg exited with code {exit_code}")
                    
            except subprocess.TimeoutExpired:
                logger.warning("FFmpeg didn't stop gracefully, forcing...")
                current_ffmpeg_process.kill()
                current_ffmpeg_process.wait()
        
        # Update database
        if current_record_id:
            # Check if file exists and has content
            if os.path.exists(video_file_path):
                file_size = os.path.getsize(video_file_path)
                file_size_kb = int(file_size / 1024)
                if file_size > 0:
                    update_record(config, current_record_id, duration, 'COMPLETED', None, file_size_kb)
                    logger.info(f"[STOP] Recording saved: {current_resi} | Duration: {duration:.1f}s | Size: {file_size_kb}KB")
                else:
                    update_record(config, current_record_id, duration, 'ERROR', 'Video file is empty', 0)
                    logger.error(f"Video file is empty!")
            else:
                update_record(config, current_record_id, duration, 'ERROR', 'Video file not created', 0)
                logger.error(f"Video file not created!")
        
        return True
        
    except Exception as e:
        logger.error(f"Stop recording error: {str(e)}")
        if current_record_id:
            update_record(config, current_record_id, 0, 'ERROR', str(e))
        return False
        
    finally:
        # Reset state
        current_ffmpeg_process = None
        current_record_id = None
        is_recording = False
        recording_start_time = None

def stop_recording():
    """Public wrapper for stop recording"""
    return stop_recording_internal()

def monitor_ffmpeg(process):
    """Monitor FFmpeg process (optional, requires psutil)"""
    try:
        import psutil
        proc = psutil.Process(process.pid)
        
        while process.poll() is None:
            time.sleep(10)  # Check every 10 seconds
            try:
                cpu = proc.cpu_percent(interval=1)
                mem = proc.memory_info().rss / 1024 / 1024  # MB
                logger.debug(f"FFmpeg Monitor - CPU: {cpu:.1f}% | Memory: {mem:.1f}MB")
            except:
                break
    except ImportError:
        pass  # psutil not installed, skip monitoring
    except:
        pass

# ============================================
# RESI VALIDATION
# ============================================

def validate_resi(code: str, prefix: str) -> tuple:
    """Validate resi format"""
    code = code.strip()
    
    if not code.startswith(prefix):
        return False, f"Invalid prefix (expected {prefix})"
    
    if len(code) < 10:
        return False, "Code too short (min 10 chars)"
    
    if not code[len(prefix):].replace(" ", "").isalnum():
        return False, "Invalid characters in resi"
    
    return True, "Valid"

def sanitize_barcode(raw_input: str, prefix: str) -> str:
    """Clean barcode input"""
    # Remove non-printable characters
    cleaned = ''.join(char for char in raw_input if ord(char) >= 32)
    cleaned = cleaned.strip()
    
    # Extract resi if multiple stuck together
    if prefix in cleaned:
        start_idx = cleaned.find(prefix)
        if start_idx >= 0:
            remaining = cleaned[start_idx:]
            end_idx = len(prefix)
            while end_idx < len(remaining) and remaining[end_idx].isalnum():
                end_idx += 1
            return remaining[:end_idx]
    
    return cleaned

# ============================================
# BARCODE LISTENER WITH SESSION LOGIN
# ============================================

# Special commands (type these to trigger actions)
CMD_LOGOUT = "LOGOUT"
CMD_GANTI = "GANTI"
CMD_STATUS = "STATUS"
CMD_HELP = "HELP"
CMD_PLATFORM = "PLATFORM"

def show_help():
    """Show available commands"""
    print("\n" + "=" * 50)
    print("📋 PERINTAH YANG TERSEDIA:")
    print("=" * 50)
    print("  LOGOUT   - Logout pegawai saat ini")
    print("  GANTI    - Ganti ke pegawai lain")
    print("  PLATFORM - Ganti platform (Shopee/Tokped/dll)")
    print("  STATUS   - Tampilkan status session")
    print("  HELP     - Tampilkan bantuan ini")
    print("-" * 50)
    print("  Shortcut Platform: S=Shopee T=Tokped L=Lazada K=Tiktok")
    print("=" * 50 + "\n")

def show_status(session_pegawai, session_platform, session_count, is_recording, active_resi):
    """Show current session status"""
    print("\n" + "=" * 50)
    print("📊 STATUS SESSION:")
    print("=" * 50)
    if session_pegawai:
        print(f"  👤 Pegawai   : {session_pegawai}")
        print(f"  🛒 Platform  : {session_platform if session_platform else 'Belum dipilih'}")
        print(f"  📦 Paket     : {session_count} rekaman")
        if is_recording:
            print(f"  🔴 Recording : {active_resi}")
        else:
            print(f"  ⚪ Recording : Tidak aktif")
    else:
        print("  ❌ Belum login")
    print("=" * 50 + "\n")

# Platform configuration
PLATFORMS = {
    "1": "SHOPEE",
    "2": "TOKOPEDIA", 
    "3": "LAZADA",
    "4": "TIKTOK",
    "5": "LAINNYA"
}

PLATFORM_SHORTCUTS = {
    "S": "SHOPEE",
    "T": "TOKOPEDIA",
    "L": "LAZADA",
    "K": "TIKTOK",  # tiKtok
    "X": "LAINNYA"
}

def do_login(prefix):
    """Login pegawai - returns name only (platform selected per scan)"""
    print("\n" + "=" * 60)
    print("🔐 LOGIN PEGAWAI")
    print("=" * 60)
    print("Platform akan dipilih saat scan resi (lebih fleksibel)")
    print("=" * 60)
    
    while True:
        try:
            name = input("\n👤 Nama pegawai (atau 'BATAL'): ").strip()
            
            if name.upper() == "BATAL":
                print("[INFO] Login dibatalkan")
                return None
            
            valid, error_msg = validate_pegawai_name(name, prefix)
            if valid:
                return name
            else:
                print(f"[ERROR] {error_msg}")
                
        except (EOFError, KeyboardInterrupt):
            return None

def select_platform(current_platform=None):
    """Select platform - returns platform name or None"""
    print("\n" + "-" * 40)
    print("🛒 PILIH PLATFORM:")
    print("-" * 40)
    for key, val in PLATFORMS.items():
        marker = " ←" if val == current_platform else ""
        print(f"   {key}. {val}{marker}")
    print("-" * 40)
    print("   Shortcut: S=Shopee T=Tokped L=Lazada K=Tiktok")
    
    while True:
        try:
            choice = input("\n🛒 Pilih (1-5 atau S/T/L/K): ").strip().upper()
            
            if choice in PLATFORMS:
                return PLATFORMS[choice]
            elif choice in PLATFORM_SHORTCUTS:
                return PLATFORM_SHORTCUTS[choice]
            elif choice == "" and current_platform:
                return current_platform  # Keep current
            else:
                print("[ERROR] Pilih 1-5 atau S/T/L/K")
                
        except (EOFError, KeyboardInterrupt):
            return current_platform

def listen_barcode():
    """Smart barcode listener with HYBRID PLATFORM MANAGEMENT"""
    global current_resi
    
    logger.info("Barcode listener started (Hybrid Platform Mode)")
    
    prefix = config.get('resi_prefix', 'JX')
    
    # Session state
    session_pegawai = None
    session_platform = None  # Can change anytime!
    session_count = 0
    
    # Recording state
    scan_count = 0
    last_scan_time = 0
    active_resi = None
    
    # Welcome screen
    print("\n" + "=" * 60)
    print("   PACKING RECORDER - HYBRID PLATFORM v4.0")
    print("=" * 60)
    print(f"   Resi format: {prefix}XXXXXXXXX")
    print("   Platform: Pilih per-scan (fleksibel)")
    print("   Ketik HELP untuk bantuan")
    print("=" * 60)
    
    try:
        while True:
            # === LOGIN REQUIRED (NAME ONLY) ===
            if not session_pegawai:
                session_pegawai = do_login(prefix)
                if session_pegawai:
                    session_count = 0
                    session_platform = None  # Will be selected on first scan
                    logger.info(f"Session started: {session_pegawai}")
                    print("\n" + "=" * 60)
                    print(f"✅ LOGIN BERHASIL!")
                    print(f"   👤 Pegawai : {session_pegawai}")
                    print(f"   🛒 Platform: Akan dipilih saat scan pertama")
                    print("=" * 60)
                    print("\n🔍 Silakan SCAN RESI untuk mulai rekam...")
                    print("   Ketik: LOGOUT | GANTI | PLATFORM | STATUS | HELP\n")
                continue
            
            # === WAIT FOR INPUT ===
            try:
                raw_input_str = input()
                clean_input = raw_input_str.strip()
            except EOFError:
                break
            except Exception as e:
                logger.debug(f"Input exception: {e}")
                continue
            
            if not clean_input:
                continue
            
            # === CHECK COMMANDS ===
            cmd_upper = clean_input.upper()
            
            if cmd_upper == CMD_HELP:
                show_help()
                continue
            
            if cmd_upper == CMD_STATUS:
                show_status(session_pegawai, session_platform, session_count, is_recording, active_resi)
                continue
            
            if cmd_upper == CMD_LOGOUT or cmd_upper == CMD_GANTI:
                if is_recording:
                    print("\n⚠️  Tidak bisa logout saat recording aktif!")
                    print(f"   Scan resi {active_resi} untuk stop dulu.\n")
                    play_warning(config)
                    continue
                
                old_name = session_pegawai
                old_platform = session_platform
                session_pegawai = None
                session_platform = None
                scan_count = 0
                active_resi = None
                
                logger.info(f"Session ended: {old_name} ({session_count} recordings)")
                print("\n" + "=" * 60)
                print(f"👋 LOGOUT: {old_name}")
                print(f"   Total rekaman session: {session_count}")
                print("=" * 60)
                
                if cmd_upper == CMD_GANTI:
                    print("\n🔄 Ganti pegawai...\n")
                    # Will loop back to login
                else:
                    print("\nSilakan tutup aplikasi atau ketik nama untuk login baru.\n")
                
                session_count = 0
                continue
            
            # === PLATFORM COMMAND - Change platform anytime ===
            if cmd_upper == CMD_PLATFORM or cmd_upper in PLATFORM_SHORTCUTS:
                if is_recording:
                    print("\n⚠️  Tidak bisa ganti platform saat recording aktif!")
                    print(f"   Scan resi {active_resi} untuk stop dulu.\n")
                    play_warning(config)
                    continue
                
                if cmd_upper in PLATFORM_SHORTCUTS:
                    # Direct shortcut: S, T, L, K
                    new_platform = PLATFORM_SHORTCUTS[cmd_upper]
                else:
                    # Full menu selection
                    new_platform = select_platform(session_platform)
                
                if new_platform:
                    old_platform = session_platform
                    session_platform = new_platform
                    logger.info(f"Platform changed: {old_platform} -> {session_platform}")
                    print(f"\n✅ Platform diubah ke: {session_platform}\n")
                continue
            
            # === PROCESS BARCODE ===
            code = sanitize_barcode(clean_input, prefix)
            
            if not code:
                continue
            
            # Anti-duplicate
            current_time = time.time()
            if current_time - last_scan_time < 0.3:
                logger.debug(f"Duplicate scan ignored: {code}")
                continue
            last_scan_time = current_time
            
            # Validate resi format
            is_valid, msg = validate_resi(code, prefix)
            
            if is_valid:
                scan_count += 1
                logger.info(f"[SCAN] {code} (#{scan_count}) | Pegawai: {session_pegawai}")
                
                # === FIRST SCAN - Start Recording ===
                if scan_count == 1:
                    active_resi = code
                    
                    # === PLATFORM SELECTION (if not set) ===
                    if not session_platform:
                        print(f"\n📦 Resi: {active_resi}")
                        print(f"   Pegawai: {session_pegawai}")
                        print("\n⚠️  Platform belum dipilih!")
                        session_platform = select_platform()
                        if not session_platform:
                            print("[CANCEL] Scan dibatalkan")
                            scan_count = 0
                            active_resi = None
                            continue
                    
                    print(f"\n📦 Resi: {active_resi}")
                    print(f"   👤 {session_pegawai} | 🛒 {session_platform}")
                    
                    if start_recording(active_resi, session_pegawai, session_platform):
                        print(f"🔴 RECORDING... [{session_platform}]")
                        print("   Scan resi lagi untuk stop")
                        play_start(config)
                    else:
                        print("[ERROR] Gagal mulai recording")
                        scan_count = 0
                        active_resi = None
                
                # === SECOND SCAN - Stop Recording ===
                elif scan_count >= 2:
                    if code == active_resi:
                        logger.info(f"[DOUBLE_SCAN] {code}")
                        
                        if is_recording and current_resi == active_resi:
                            if stop_recording():
                                session_count += 1
                                print(f"✅ VIDEO TERSIMPAN! (Total: {session_count})")
                                print(f"\n🔍 Scan resi berikutnya untuk lanjut...\n")
                                play_success(config)
                                scan_count = 0
                                active_resi = None
                            else:
                                print("[ERROR] Gagal menyimpan video")
                        else:
                            logger.warning("Recording state mismatch")
                    else:
                        # === WRONG RESI ===
                        logger.warning(f"WRONG RESI! Expected {active_resi}, got {code}")
                        print("")
                        print("🚨" * 25)
                        print("⚠️  RESI SALAH!")
                        print(f"    Sedang rekam  : {active_resi}")
                        print(f"    Kamu scan     : {code}")
                        print(f"    ➡️  Scan ulang : {active_resi}")
                        print("🚨" * 25)
                        print("")
                        play_warning(config)
                        scan_count = 2  # Stay waiting for correct resi
            else:
                # Not a valid resi - might be a command typo
                if len(clean_input) > 3:
                    logger.warning(f"Invalid barcode: {code} ({msg})")
                    print(f"[INVALID] {code} - {msg}")
    
    except KeyboardInterrupt:
        logger.info("Barcode listener stopped by user")
        if is_recording:
            logger.warning("Force stopping current recording...")
            stop_recording()
        
        if session_pegawai:
            logger.info(f"Session ended: {session_pegawai} ({session_count} recordings)")

# ============================================
# MAIN
# ============================================

def main():
    global config, logger
    
    # Load config
    config = load_config()
    
    # Save config to ensure new keys are written
    save_config(config)
    
    # Setup logging
    logger = setup_logging(config)
    
    logger.info("=" * 60)
    logger.info("PACKING RECORDING SYSTEM - FFMPEG VERSION v1.0")
    logger.info("=" * 60)
    
    # Check if FFmpeg mode is enabled
    if not config.get('use_ffmpeg', True):
        logger.error("FFmpeg mode is disabled in config. Set 'use_ffmpeg': true")
        sys.exit(1)
    
    # Initialize database
    if not init_database(config):
        logger.critical("Database initialization failed")
        sys.exit(1)
    
    # Check FFmpeg availability
    try:
        result = subprocess.run(
            [config.get('ffmpeg_path', 'ffmpeg'), '-version'],
            capture_output=True,
            timeout=5
        )
        if result.returncode != 0:
            logger.error("FFmpeg not working properly")
            logger.error("Run: python check_ffmpeg.py")
            sys.exit(1)
        logger.info("FFmpeg available")
    except FileNotFoundError:
        logger.error("FFmpeg not found! Install it first:")
        logger.error("  1. winget install ffmpeg")
        logger.error("  2. Or download from https://ffmpeg.org/download.html")
        logger.error("  3. Run: python check_ffmpeg.py")
        sys.exit(1)
    except Exception as e:
        logger.error(f"FFmpeg check failed: {e}")
        sys.exit(1)
    
    logger.info(f"RTSP URL: {config['rtsp_url'][:50]}...")
    logger.info(f"Recordings: {config['recordings_folder']}")
    
    # Start barcode listener (main thread)
    listen_barcode()
    
    logger.info("Application terminated")

if __name__ == "__main__":
    main()
