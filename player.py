import cv2
import time
import random
import numpy as np
import pygame

from config import (
    WINDOW_NAME, FREEZE_HOLD_SECONDS,
    ZOOM_PUNCH_ENABLED, ZOOM_PUNCH_FRAMES, ZOOM_PUNCH_START_SCALE,
    GLITCH_ENABLED, GLITCH_FRAMES,
    TEXT_OVERLAY_ENABLED, AURA_TEXT_PREFIX, AURA_TEXT_MIN, AURA_TEXT_MAX,
    TEXT_PULSE_SPEED, AUDIO_ENABLED, MIN_EDIT_DURATION_SECONDS
)
from loader import get_random_audio, get_random_clip

pygame.mixer.init()


def play_aura_edit(clip_path_ignored, captured_frame):
    """
    clip_path_ignored kept for backwards-compat with main.py's call signature —
    we now pick our own chain of clips internally instead of playing one fixed clip.
    """
    _start_audio()
    edit_start_time = time.time()

    # Pick a random moment somewhere in the middle of the edit's guaranteed
    # runtime for the freeze to land — different clip/spot every trigger.
    freeze_trigger_time = edit_start_time + random.uniform(
        0.25 * MIN_EDIT_DURATION_SECONDS, 0.75 * MIN_EDIT_DURATION_SECONDS
    )

    state = {
        "freeze_done": False,
        "freeze_trigger_time": freeze_trigger_time,
        "last_dims": None,  # (w, h) of most recently played segment, for fallback
    }

    last_clip_path = None

    while True:
        clip_path = get_random_clip(exclude=last_clip_path)
        last_clip_path = clip_path

        played_full_loop = _play_clip_once(clip_path, captured_frame, edit_start_time, state)

        elapsed = time.time() - edit_start_time
        if elapsed >= MIN_EDIT_DURATION_SECONDS:
            break
        if not played_full_loop:
            break  # user quit early

    # Fallback: if we somehow finished the whole edit without ever crossing
    # the freeze trigger time (e.g. clips ran shorter than expected), force
    # it in now using the last segment's dimensions so every edit gets one.
    if not state["freeze_done"] and state["last_dims"] is not None:
        w, h = state["last_dims"]
        freeze_img = cv2.resize(captured_frame, (w, h))
        _play_freeze_sequence(freeze_img)

    _stop_audio()


def _play_clip_once(clip_path, captured_frame, edit_start_time, state):
    """
    Plays one clip start to finish. Checks each frame against the shared
    freeze_trigger_time and fires the freeze mid-playback if this is the
    clip that happens to be on screen when the trigger time arrives.
    Returns True if it played through naturally, False if user quit.
    """
    cap = cv2.VideoCapture(clip_path)
    if not cap.isOpened():
        print(f"Could not open clip: {clip_path}")
        return False

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30
    frame_delay = 1.0 / fps

    ret, frame = cap.read()
    if not ret or frame is None:
        print(f"Could not read any frames from: {clip_path}")
        cap.release()
        return False

    frame_h, frame_w = frame.shape[:2]
    state["last_dims"] = (frame_w, frame_h)

    while True:
        cv2.imshow(WINDOW_NAME, frame)

        if not state["freeze_done"] and time.time() >= state["freeze_trigger_time"]:
            freeze_img = cv2.resize(captured_frame, (frame_w, frame_h))
            _play_freeze_sequence(freeze_img)
            state["freeze_done"] = True

        if cv2.waitKey(int(frame_delay * 1000)) & 0xFF == ord('q'):
            cap.release()
            return False

        ret, frame = cap.read()
        if not ret:
            break

    cap.release()
    return True


# ---------------- Audio ----------------

def _start_audio():
    if not AUDIO_ENABLED:
        return
    track = get_random_audio()
    if track is None:
        return
    try:
        pygame.mixer.music.load(track)
        pygame.mixer.music.play()
    except Exception as e:
        print(f"Audio failed to load/play: {e}")


def _stop_audio():
    if AUDIO_ENABLED:
        pygame.mixer.music.stop()


# ---------------- Freeze frame FX pipeline (unchanged) ----------------

def _play_freeze_sequence(base_img):
    aura_number = random.randint(AURA_TEXT_MIN, AURA_TEXT_MAX)
    label = f"{AURA_TEXT_PREFIX}{aura_number}"

    elapsed_fx_time = 0.0
    if ZOOM_PUNCH_ENABLED:
        elapsed_fx_time += _zoom_punch(base_img, label)
    if GLITCH_ENABLED:
        elapsed_fx_time += _glitch_flash(base_img, label)

    remaining = max(FREEZE_HOLD_SECONDS - elapsed_fx_time, 0.3)
    _hold_static(base_img, label, remaining)


def _zoom_punch(img, label):
    h, w = img.shape[:2]
    start = time.time()
    for i in range(ZOOM_PUNCH_FRAMES):
        t = i / max(ZOOM_PUNCH_FRAMES - 1, 1)
        scale = ZOOM_PUNCH_START_SCALE - t * (ZOOM_PUNCH_START_SCALE - 1.0)
        zoomed = cv2.resize(img, None, fx=scale, fy=scale)
        zh, zw = zoomed.shape[:2]
        y0 = max((zh - h) // 2, 0)
        x0 = max((zw - w) // 2, 0)
        cropped = zoomed[y0:y0 + h, x0:x0 + w]
        cropped = cv2.resize(cropped, (w, h))
        frame = _draw_text(cropped, label, pulse_phase=i)
        cv2.imshow(WINDOW_NAME, frame)
        cv2.waitKey(30)
    return time.time() - start


def _glitch_flash(img, label):
    start = time.time()
    h, w = img.shape[:2]
    for i in range(GLITCH_FRAMES):
        if i % 2 == 0:
            b, g, r = cv2.split(img)
            shift = random.randint(4, 12)
            m = np.float32([[1, 0, shift], [0, 1, 0]])
            r_shifted = cv2.warpAffine(r, m, (w, h))
            glitched = cv2.merge((b, g, r_shifted))
        else:
            glitched = cv2.convertScaleAbs(img, alpha=1.6, beta=60)
        frame = _draw_text(glitched, label, pulse_phase=i)
        cv2.imshow(WINDOW_NAME, frame)
        cv2.waitKey(25)
    return time.time() - start


def _hold_static(img, label, seconds):
    start = time.time()
    styled_base = cv2.convertScaleAbs(img, alpha=1.1, beta=10)
    frame_idx = 0
    while time.time() - start < seconds:
        frame = _draw_text(styled_base, label, pulse_phase=frame_idx)
        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(30) & 0xFF == ord('q'):
            break
        frame_idx += 1


def _draw_text(img, label, pulse_phase=0):
    if not TEXT_OVERLAY_ENABLED:
        return img
    out = img.copy()
    h, w = out.shape[:2]
    pulse = 1.0 + 0.15 * np.sin(pulse_phase / TEXT_PULSE_SPEED * np.pi)
    font_scale = 1.8 * pulse
    thickness = 3
    (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, font_scale, thickness)
    x = (w - text_w) // 2
    y = h - 60
    cv2.putText(out, label, (x, y), cv2.FONT_HERSHEY_DUPLEX, font_scale, (0, 0, 0), thickness + 3)
    cv2.putText(out, label, (x, y), cv2.FONT_HERSHEY_DUPLEX, font_scale, (0, 215, 255), thickness)
    return out