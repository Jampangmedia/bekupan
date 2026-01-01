#!/usr/bin/env python3
"""
SYSTEM PRE-FLIGHT CHECK
Verifies FFmpeg installation and RTSP connection before running main app.

Usage:
    python check_ffmpeg.py
"""

import subprocess
import sys
import json
import os

def check_ffmpeg():
    """Check if FFmpeg is installed and accessible"""
    print("\n[1/2] Checking FFmpeg installation...")
    
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        
        if result.returncode == 0:
            # Extract version from first line
            version_line = result.stdout.split('\n')[0]
            print(f"   ✅ FFmpeg installed")
            print(f"   Version: {version_line}")
            return True
        else:
            print("   ❌ FFmpeg returned error")
            return False
            
    except FileNotFoundError:
        print("   ❌ FFmpeg NOT FOUND in PATH")
        print("\n   Installation options:")
        print("   1. Windows: winget install ffmpeg")
        print("   2. Download: https://ffmpeg.org/download.html")
        print("   3. After install, restart Command Prompt")
        return False
        
    except subprocess.TimeoutExpired:
        print("   ❌ FFmpeg timed out")
        return False
        
    except Exception as e:
        print(f"   ❌ Error checking FFmpeg: {e}")
        return False


def check_rtsp(url: str):
    """Test RTSP connection using FFmpeg"""
    print(f"\n[2/2] Testing RTSP connection...")
    print(f"   URL: {url[:50]}..." if len(url) > 50 else f"   URL: {url}")
    
    # Hide password in log
    display_url = url
    if '@' in url:
        parts = url.split('@')
        display_url = f"rtsp://****@{parts[-1]}"
    
    try:
        # Test connection with 2 second recording to null
        cmd = [
            'ffmpeg',
            '-rtsp_transport', 'tcp',
            '-timeout', '10000000',  # 10s timeout in microseconds
            '-i', url,
            '-t', '2',               # Record 2 seconds
            '-f', 'null',            # Output to null
            '-loglevel', 'error',
            '-'
        ]
        
        print("   Testing connection (2 seconds)...")
        
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            timeout=15
        )
        
        if result.returncode == 0:
            print("   ✅ RTSP connection SUCCESSFUL")
            return True
        else:
            print("   ❌ RTSP connection FAILED")
            stderr = result.stderr.decode('utf-8', errors='ignore')
            if stderr:
                # Show first 300 chars of error
                print(f"   Error: {stderr[:300]}")
            return False
            
    except subprocess.TimeoutExpired:
        print("   ❌ RTSP connection TIMED OUT")
        print("   Check: Network connection, camera IP, firewall")
        return False
        
    except Exception as e:
        print(f"   ❌ Error testing RTSP: {e}")
        return False


def check_disk_space(folder: str, min_gb: float = 10.0):
    """Check if enough disk space is available"""
    print(f"\n[BONUS] Checking disk space for '{folder}'...")
    
    try:
        import shutil
        total, used, free = shutil.disk_usage(folder)
        free_gb = free / (1024**3)
        total_gb = total / (1024**3)
        
        print(f"   Free: {free_gb:.1f} GB / {total_gb:.1f} GB")
        
        if free_gb >= min_gb:
            print(f"   ✅ Sufficient space (min {min_gb} GB required)")
            return True
        else:
            print(f"   ⚠️ Low disk space! Minimum {min_gb} GB recommended")
            return False
            
    except Exception as e:
        print(f"   ⚠️ Could not check disk space: {e}")
        return True  # Don't fail on this check


def main():
    print("=" * 60)
    print(" SYSTEM PRE-FLIGHT CHECK")
    print(" Packing Recording System - FFmpeg Version")
    print("=" * 60)
    
    # Load config
    config_file = os.path.join(os.path.dirname(__file__), 'config.json')
    
    if not os.path.exists(config_file):
        print(f"\n❌ Config file not found: {config_file}")
        print("   Run main application once to generate config.json")
        sys.exit(1)
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"\n❌ Error loading config: {e}")
        sys.exit(1)
    
    # Run checks
    results = []
    
    # Check 1: FFmpeg
    ffmpeg_ok = check_ffmpeg()
    results.append(("FFmpeg Installation", ffmpeg_ok))
    
    # Check 2: RTSP (only if FFmpeg is OK)
    if ffmpeg_ok:
        rtsp_ok = check_rtsp(config.get('rtsp_url', ''))
        results.append(("RTSP Connection", rtsp_ok))
    else:
        print("\n[2/2] Skipping RTSP test (FFmpeg not available)")
        results.append(("RTSP Connection", False))
    
    # Bonus: Disk space
    recordings_folder = config.get('recordings_folder', 'recordings')
    if not os.path.isabs(recordings_folder):
        recordings_folder = os.path.join(os.path.dirname(__file__), recordings_folder)
    
    os.makedirs(recordings_folder, exist_ok=True)
    check_disk_space(recordings_folder)
    
    # Summary
    print("\n" + "=" * 60)
    print(" SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ ALL CHECKS PASSED - System ready for FFmpeg recording!")
        print("\nNext step: python packing_recorder_ffmpeg.py")
        sys.exit(0)
    else:
        print("\n❌ SOME CHECKS FAILED - Fix issues before proceeding")
        print("\nIf FFmpeg not installed:")
        print("   1. Download from https://ffmpeg.org/download.html")
        print("   2. Or run: winget install ffmpeg")
        print("   3. Restart Command Prompt after install")
        sys.exit(1)


if __name__ == '__main__':
    main()
