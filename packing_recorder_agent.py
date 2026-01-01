#!/usr/bin/env python3
"""
PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0
Auto-recovery, Smart logging, Real-time monitoring

FEATURES:
- Auto-recovery jika camera disconnect
- Smart barcode pattern detection
- Real-time performance monitoring
- Intelligent error handling
- Config file management
- Detailed logging untuk debugging

INSTALL:
  pip install opencv-python pyyaml

RUN:
  python packing_recorder_agent.py
"""

import cv2
import sqlite3
import os
import json
import time
import threading
import sys
from datetime import datetime
from pathlib import Path
import logging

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
    "reconnect_attempts": 3,
    "reconnect_delay": 2,
    "max_recording_duration": 1800,
    "resi_prefix": "JX",
    "video_width": 1280,
    "video_height": 720,
    "video_fps": 30,
    "enable_debug": True,
    "headless_mode": True
}

def load_config():
    """Load atau create config file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    else:
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

def save_config(config):
    """Save config ke file"""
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
        f"packing_recorder_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    
    logging.basicConfig(
        level=logging.DEBUG if config['enable_debug'] else logging.INFO,
        format='[%(asctime)s] [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

# ============================================
# DATABASE
# ============================================

def init_database(config, logger):
    """Initialize database dengan error handling"""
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
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index untuk faster queries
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

def insert_record(config, resi, pegawai, logger):
    """Insert new recording record"""
    try:
        conn = sqlite3.connect(config['database_file'])
        cursor = conn.cursor()
        
        waktu_mulai = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO packing_records (resi, pegawai, waktu_mulai, status)
            VALUES (?, ?, ?, 'RECORDING')
        ''', (resi, pegawai, waktu_mulai))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Record created: {resi} | {pegawai} (ID: {record_id})")
        return record_id
    
    except Exception as e:
        logger.error(f"Insert record failed: {str(e)}")
        return None

def update_record(config, record_id, file_video, durasi, logger):
    """Update record setelah recording selesai"""
    try:
        conn = sqlite3.connect(config['database_file'])
        cursor = conn.cursor()
        
        waktu_selesai = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            UPDATE packing_records
            SET waktu_selesai = ?, durasi_detik = ?, file_video = ?, status = 'COMPLETED'
            WHERE id = ?
        ''', (waktu_selesai, int(durasi), file_video, record_id))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Record updated: ID={record_id}, duration={durasi:.1f}s")
        return True
    
    except Exception as e:
        logger.error(f"Update record failed: {str(e)}")
        return False

# ============================================
# SMART CAMERA HANDLER
# ============================================

class SmartCameraRecorder:
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.cap = None
        self.out = None
        self.recording = False
        self.frame_count = 0
        self.start_time = None
        self.current_resi = None
        self.current_pegawai = None
        self.current_record_id = None
        self.video_file = None
        self.connection_attempts = 0
        self.last_error_time = None
        self.performance_stats = {
            'total_frames': 0,
            'dropped_frames': 0,
            'write_errors': 0
        }
        
    def connect(self, attempt=1):
        """Smart camera connection dengan retry logic"""
        max_attempts = self.config['reconnect_attempts']
        
        if attempt == 1:
            self.logger.info(f"Connecting to camera: {self.config['rtsp_url']}")
        
        self.cap = cv2.VideoCapture(self.config['rtsp_url'])
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer
        
        # Test koneksi
        ret, frame = self.cap.read()
        
        if ret:
            self.logger.info(f"[OK] Camera connected (attempt {attempt}/{max_attempts})")
            self.connection_attempts = 0
            return True
        else:
            self.cap.release()
            
            if attempt < max_attempts:
                wait_time = self.config['reconnect_delay']
                self.logger.warning(
                    f"Camera connect failed (attempt {attempt}/{max_attempts}). "
                    f"Retrying in {wait_time}s..."
                )
                time.sleep(wait_time)
                return self.connect(attempt + 1)
            else:
                self.logger.error(
                    f"[FAIL] Camera connection failed after {max_attempts} attempts"
                )
                return False
    
    def start_recording(self, resi, pegawai):
        """Start recording dengan validation"""
        if self.recording:
            self.logger.warning("Already recording! Stop previous first")
            return False
        
        # Validate input
        if not resi or not pegawai:
            self.logger.error("Invalid input: resi or pegawai empty")
            return False
        
        try:
            self.recording = True
            self.current_resi = resi
            self.current_pegawai = pegawai
            self.start_time = datetime.now()
            self.frame_count = 0
            
            # Insert ke database
            self.current_record_id = insert_record(
                self.config, resi, pegawai, self.logger
            )
            
            if not self.current_record_id:
                self.recording = False
                return False
            
            # Create filename
            timestamp = self.start_time.strftime("%Y%m%d_%H%M%S")
            self.video_file = os.path.join(
                self.config['recordings_folder'],
                f"pak_{resi}_{pegawai}_{timestamp}.mp4"
            )
            
            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.out = cv2.VideoWriter(
                self.video_file,
                fourcc,
                self.config['video_fps'],
                (self.config['video_width'], self.config['video_height'])
            )
            
            self.logger.info(
                f"[REC] START RECORDING: {resi} | Pegawai: {pegawai} | "
                f"File: {self.video_file}"
            )
            
            return True
        
        except Exception as e:
            self.logger.error(f"Start recording error: {str(e)}")
            self.recording = False
            return False
    
    def stop_recording(self):
        """Stop recording dengan proper cleanup"""
        if not self.recording:
            self.logger.warning("Not currently recording")
            return False
        
        try:
            self.recording = False
            stop_time = datetime.now()
            duration = (stop_time - self.start_time).total_seconds()
            
            # Release writer
            if self.out:
                self.out.release()
            
            # Update database
            if self.current_record_id:
                update_record(
                    self.config,
                    self.current_record_id,
                    self.video_file,
                    duration,
                    self.logger
                )
            
            self.logger.info(
                f"[STOP] STOP RECORDING: {self.current_resi} | "
                f"Duration: {duration:.1f}s | "
                f"Frames: {self.frame_count}"
            )
            
            # Log performance stats
            if self.frame_count > 0:
                drop_rate = (self.performance_stats['dropped_frames'] / self.frame_count) * 100
                self.logger.debug(
                    f"Performance - Total: {self.frame_count}, "
                    f"Dropped: {self.performance_stats['dropped_frames']}, "
                    f"Drop rate: {drop_rate:.2f}%"
                )
            
            return True
        
        except Exception as e:
            self.logger.error(f"Stop recording error: {str(e)}")
            return False
    
    def capture_loop(self):
        """Main capture loop dengan error handling"""
        self.logger.info("Camera capture loop started")
        
        frame_read_errors = 0
        max_errors = 10
        
        while True:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    frame_read_errors += 1
                    self.logger.warning(
                        f"Frame read error ({frame_read_errors}/{max_errors})"
                    )
                    
                    if frame_read_errors >= max_errors:
                        self.logger.error(
                            "Too many frame read errors. Attempting camera reconnect..."
                        )
                        
                        if self.recording:
                            self.stop_recording()
                        
                        self.cap.release()
                        
                        if self.connect():
                            self.logger.info("Camera reconnected, resuming...")
                            frame_read_errors = 0
                        else:
                            self.logger.critical("Camera reconnection failed. Exiting.")
                            break
                    
                    time.sleep(0.1)
                    continue
                
                frame_read_errors = 0
                
                # Resize frame
                frame_resized = cv2.resize(
                    frame,
                    (self.config['video_width'], self.config['video_height'])
                )
                
                # Write jika recording
                if self.recording:
                    try:
                        self.out.write(frame_resized)
                        self.frame_count += 1
                        self.performance_stats['total_frames'] += 1
                        
                        # Check max duration
                        duration = (datetime.now() - self.start_time).total_seconds()
                        if duration > self.config['max_recording_duration']:
                            self.logger.warning(
                                "Max recording duration reached. Auto-stopping..."
                            )
                            self.stop_recording()
                    
                    except Exception as e:
                        self.performance_stats['write_errors'] += 1
                        self.performance_stats['dropped_frames'] += 1
                        self.logger.error(f"Frame write error: {str(e)}")
                
                # Display status (only if not headless)
                if not self.config.get('headless_mode', False):
                    self._draw_status(frame_resized)
                    # Show window
                    cv2.imshow('Packing Recorder - Smart Agent Mode (Press Q to exit)', frame_resized)
                    # Check exit
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        self.logger.info("User initiated exit")
                        break
            
            except Exception as e:
                self.logger.error(f"Capture loop error: {str(e)}")
                time.sleep(0.1)
        
        self.logger.info("Capture loop ended")
        self.cap.release()
        cv2.destroyAllWindows()
    
    def _draw_status(self, frame):
        """Draw status overlay pada frame"""
        if self.recording:
            status_text = "RECORDING"
            color = (0, 255, 0)
            cv2.putText(frame, status_text, (50, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 3)
            cv2.putText(frame, f"Resi: {self.current_resi}", (50, 120),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            cv2.putText(frame, f"Frame: {self.frame_count}", (50, 170),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        else:
            status_text = "IDLE"
            color = (0, 0, 255)
            cv2.putText(frame, status_text, (50, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 3)

# ============================================
# SMART BARCODE LISTENER
# ============================================

def validate_resi(code, config):
    """Smart resi validation"""
    if not code.startswith(config['resi_prefix']):
        return False, "Invalid prefix"
    
    if len(code) < 10:
        return False, "Code too short"
    
    if not code[2:].isdigit():
        return False, "Non-numeric suffix"
    
    return True, "Valid"

def validate_pegawai_name(name, config):
    """Validate pegawai name input"""
    n = name.strip()
    
    if not n:
        return False, "Nama pegawai tidak boleh kosong"
    
    prefix = config.get('resi_prefix', 'JX')
    if n.upper().startswith(prefix):
        return False, f"Nama tidak boleh format resi (tidak boleh diawali '{prefix}')"
    
    if len(n) < 2:
        return False, "Nama pegawai minimal 2 karakter"
    
    if len(n) > 50:
        return False, "Nama pegawai maksimal 50 karakter"
    
    if not n.replace(" ", "").replace("-", "").isalpha():
        return False, "Nama hanya boleh huruf, spasi, dan tanda hubung"
    
    return True, "OK"

def listen_barcode(recorder, config, logger):
    """Smart barcode listener dengan pattern detection"""
    
    logger.info("Barcode listener started")
    
    last_scan_time = 0
    current_resi = None
    scan_count = 0
    recent_scans = {}  # Track recent scans untuk avoid duplicate
    
    def sanitize_barcode(raw_input):
        """Clean barcode input - remove control characters and extract valid resi"""
        # Remove ALL non-printable characters (ASCII 0-31)
        cleaned = ''.join(char for char in raw_input if ord(char) >= 32)
        cleaned = cleaned.strip()
        
        # If there are multiple resi codes stuck together, take the first valid one
        # Example: "^BJX123^BJX456" -> after cleaning "JX123JX456" -> extract "JX123"
        prefix = config.get('resi_prefix', 'JX')
        if prefix in cleaned:
            # Find first occurrence of prefix
            start_idx = cleaned.find(prefix)
            if start_idx >= 0:
                # Extract from prefix to next non-alphanumeric or end
                remaining = cleaned[start_idx:]
                # Find end of resi (prefix + digits)
                end_idx = len(prefix)
                while end_idx < len(remaining) and remaining[end_idx].isdigit():
                    end_idx += 1
                return remaining[:end_idx]
        
        return cleaned
    
    print("\n" + "="*60)
    print("BARCODE SCANNER LISTENER - SMART AGENT MODE")
    print("="*60)
    print(f"Resi format: {config['resi_prefix']} + digits")
    print("Catatan: Karakter ^B dari scanner akan muncul tapi diabaikan")
    print("="*60 + "\n")
    
    try:
        while True:
            try:
                raw_code = input()
                # DEBUG: Show what was received
                print(f"[DEBUG] Raw input received: {repr(raw_code)}")
                code = sanitize_barcode(raw_code)
                print(f"[DEBUG] After sanitize: {repr(code)}")
            except EOFError:
                break
            except Exception as e:
                print(f"[DEBUG] Exception: {e}")
                continue
            
            if not code:
                print("[DEBUG] Code is empty after sanitization")
                continue
            
            # Anti-duplicate logic
            current_time = time.time()
            if current_time - last_scan_time < 0.3:
                logger.debug(f"Duplicate scan ignored: {code}")
                continue
            
            last_scan_time = current_time
            
            # Validate resi format
            is_valid, msg = validate_resi(code, config)
            
            if is_valid:
                scan_count += 1
                logger.info(f"[SCAN] {code} (#{scan_count}) | {datetime.now().strftime('%H:%M:%S')}")
                
                # FIRST SCAN
                if scan_count == 1:
                    current_resi = code
                    print(f"[INFO] Resi detected: {current_resi}")
                    
                    # Get and validate pegawai name
                    while True:
                        pegawai = input("[INPUT] Nama pegawai: ").strip()
                        valid, error_msg = validate_pegawai_name(pegawai, config)
                        if valid:
                            break
                        else:
                            print(f"[ERROR] {error_msg}")
                    
                    if recorder.start_recording(current_resi, pegawai):
                        print("[OK] Recording started!")
                    else:
                        print("[ERROR] Failed to start recording")
                        scan_count = 0
                
                # SECOND SCAN (DOUBLE SCAN)
                elif scan_count >= 2:
                    if code == current_resi:
                        logger.info(f"[DOUBLE_SCAN] {code}")
                        
                        if recorder.recording and recorder.current_resi == current_resi:
                            if recorder.stop_recording():
                                print("[OK] Video saved!")
                                scan_count = 0
                                current_resi = None
                        else:
                            logger.warning("Recording state mismatch")
                    else:
                        logger.warning(f"Different resi: expected {current_resi}, got {code}")
            else:
                logger.warning(f"Invalid barcode: {code} ({msg})")
                print(f"[INVALID] {code} - {msg}")
    
    except KeyboardInterrupt:
        logger.info("Barcode listener stopped by user")
        if recorder.recording:
            logger.warning("Force stopping current recording...")
            recorder.stop_recording()

# ============================================
# MAIN
# ============================================

def main():
    # Load config
    config = load_config()
    
    # Setup logging
    logger = setup_logging(config)
    
    logger.info("="*60)
    logger.info("PACKING RECORDING SYSTEM - SMART AGENT MODE v3.0")
    logger.info("="*60)
    
    # Initialize database
    if not init_database(config, logger):
        logger.critical("Database initialization failed")
        sys.exit(1)
    
    # Initialize camera
    recorder = SmartCameraRecorder(config, logger)
    
    if not recorder.connect():
        logger.critical("Camera connection failed")
        sys.exit(1)
    
    # Start camera thread
    camera_thread = threading.Thread(target=recorder.capture_loop, daemon=True)
    camera_thread.start()
    
    logger.info("Camera capture thread started")
    
    # Start barcode listener (main thread)
    listen_barcode(recorder, config, logger)
    
    logger.info("Application terminated")

if __name__ == "__main__":
    main()
