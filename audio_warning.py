# Audio Warning Module
# Untuk digunakan di dashboard dan script packing recorder

import os
import threading

def play_sound(sound_file: str, config: dict = None):
    """
    Play audio file (WAV format) for warnings/notifications.
    Non-blocking - runs in separate thread.
    
    Args:
        sound_file: Path to WAV file (relative or absolute)
        config: Optional config dict to check if audio is enabled
    
    Usage:
        from audio_warning import play_sound, play_warning, play_success
        
        # Direct call
        play_sound("sounds/warning.wav")
        
        # With config check
        play_sound("sounds/warning.wav", config)
        
        # Helper functions
        play_warning(config)  # Plays warning sound
        play_success(config)  # Plays success sound
        play_start(config)    # Plays start sound
    """
    # Check if audio is enabled
    if config and not config.get('audio_enabled', True):
        return
    
    def _play():
        try:
            import winsound
            if os.path.exists(sound_file):
                winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                # Fallback: beep if file not found
                winsound.Beep(1000, 300)
        except Exception as e:
            print(f"[AUDIO] Error playing sound: {e}")
    
    # Run in thread to not block main execution
    thread = threading.Thread(target=_play, daemon=True)
    thread.start()


def play_warning(config: dict = None):
    """Play warning sound (wrong resi, error, etc.)"""
    sound_file = "sounds/warning.wav"
    if config:
        sound_file = config.get('audio_warning_file', sound_file)
    play_sound(sound_file, config)


def play_success(config: dict = None):
    """Play success sound (recording saved, etc.)"""
    sound_file = "sounds/success.wav"
    if config:
        sound_file = config.get('audio_success_file', sound_file)
    play_sound(sound_file, config)


def play_start(config: dict = None):
    """Play start sound (recording started, etc.)"""
    sound_file = "sounds/start.wav"
    if config:
        sound_file = config.get('audio_start_file', sound_file)
    play_sound(sound_file, config)


def beep_warning():
    """Simple beep warning (no file needed)"""
    try:
        import winsound
        # 3 beeps
        for _ in range(3):
            winsound.Beep(1500, 200)  # High pitch, short
            winsound.Beep(500, 100)   # Pause
    except:
        pass


def beep_success():
    """Simple beep success (no file needed)"""
    try:
        import winsound
        winsound.Beep(800, 150)
        winsound.Beep(1000, 150)
        winsound.Beep(1200, 300)
    except:
        pass


# Test function
if __name__ == "__main__":
    print("Testing audio module...")
    print("1. Testing beep warning...")
    beep_warning()
    
    import time
    time.sleep(1)
    
    print("2. Testing beep success...")
    beep_success()
    
    print("\nAudio module ready!")
    print("\nUntuk custom sound:")
    print("1. Buat folder 'sounds/' di project")
    print("2. Letakkan file .wav:")
    print("   - sounds/warning.wav (untuk warning)")
    print("   - sounds/success.wav (untuk sukses)")
    print("   - sounds/start.wav (untuk mulai rekam)")
