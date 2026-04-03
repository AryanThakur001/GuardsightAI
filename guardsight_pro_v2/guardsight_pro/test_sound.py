"""
GuardSight AI — Alarm Sound Test Utility
==========================================
Run this script to verify your alarm MP3 is working
before starting the main detection system.

Usage:
    python test_sound.py
"""

import time
from pathlib import Path
import pygame


def test_alarm():
    # Find any MP3 in the current directory
    mp3_files = list(Path(".").glob("*.mp3"))
    if not mp3_files:
        print("❌ No .mp3 file found in current directory.")
        print("   Place alarm.mp3 (or any .mp3) in the same folder.")
        return

    mp3_path = mp3_files[0]
    print(f"🔊 Found alarm file: {mp3_path}")
    print("   Initialising pygame mixer...")

    try:
        pygame.mixer.init()
        sound = pygame.mixer.Sound(str(mp3_path))
        sound.set_volume(1.0)

        print("   Playing for 3 seconds...")
        sound.play()
        time.sleep(3)
        sound.stop()
        pygame.quit()
        print("✅ Alarm test PASSED — sound works correctly.")
    except Exception as e:
        print(f"❌ Alarm test FAILED: {e}")


if __name__ == "__main__":
    test_alarm()
