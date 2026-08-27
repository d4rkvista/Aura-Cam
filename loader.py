import os
import random
import cv2
from config import CLIPS_DIR

VIDEO_EXT = (".mp4", ".mov", ".avi", ".mkv")
AUDIO_EXT = (".mp3", ".wav")

# Cache of validated clips, populated once at startup by validate_clips()
_valid_clips_cache = None


def _files_with_ext(exts):
    if not os.path.isdir(CLIPS_DIR):
        return []
    return [
        os.path.join(CLIPS_DIR, f)
        for f in os.listdir(CLIPS_DIR)
        if f.lower().endswith(exts)
    ]


def get_clip_list():
    """Raw scan of clips dir, no validation. Used by validate_clips()."""
    return _files_with_ext(VIDEO_EXT)


def validate_clips(verbose=True):
    global _valid_clips_cache
    candidates = get_clip_list()
    valid = []
    bad = []

    for path in candidates:
        if verbose:
            print(f"  checking: {os.path.basename(path)}...", end=" ", flush=True)

        cap = cv2.VideoCapture(path, cv2.CAP_FFMPEG)
        ok = False
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None and frame.shape[0] > 0 and frame.shape[1] > 0:
                ok = True
        cap.release()

        if ok:
            valid.append(path)
            if verbose:
                print("OK")
        else:
            bad.append(path)
            if verbose:
                print("REJECTED")

    _valid_clips_cache = valid

    if verbose:
        print(f"[Aura-Cam] Clip validation: {len(valid)} good, {len(bad)} rejected.")

    return valid, bad

def get_random_clip(exclude=None):
    global _valid_clips_cache
    if _valid_clips_cache is None:
        validate_clips(verbose=False)

    if not _valid_clips_cache:
        raise FileNotFoundError(f"No playable video clips found in {CLIPS_DIR}")

    pool = _valid_clips_cache
    if exclude is not None and len(pool) > 1:
        pool = [c for c in pool if c != exclude]

    return random.choice(pool)

def get_audio_list():
    return _files_with_ext(AUDIO_EXT)


def get_random_audio():
    audio = get_audio_list()
    if not audio:
        return None
    return random.choice(audio)