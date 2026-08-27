import cv2
import time
from config import MOTION_THRESHOLD, COOLDOWN_SECONDS, MIN_CONTOUR_AREA

class MotionDetector:
    def __init__(self):
        self.back_sub = cv2.createBackgroundSubtractorMOG2(
            history=300, varThreshold=25, detectShadows=False
        )
        self.last_trigger_time = 0

    def compute_intensity(self, frame):
        fg_mask = self.back_sub.apply(frame)
        fg_mask = cv2.medianBlur(fg_mask, 5)

        # Filter out small noise via contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        moving_pixels = sum(cv2.contourArea(c) for c in contours if cv2.contourArea(c) > MIN_CONTOUR_AREA)

        total_pixels = frame.shape[0] * frame.shape[1]
        intensity_pct = (moving_pixels / total_pixels) * 100
        return intensity_pct, fg_mask

    def should_trigger(self, intensity_pct):
        now = time.time()
        if intensity_pct >= MOTION_THRESHOLD and (now - self.last_trigger_time) > COOLDOWN_SECONDS:
            self.last_trigger_time = now
            return True
        return False