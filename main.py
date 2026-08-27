import cv2
from config import CAM_INDEX, WINDOW_NAME
from motion import MotionDetector
from loader import get_random_clip, validate_clips
from player import play_aura_edit

def main():
    print("Validating clips...")
    valid, bad = validate_clips()
    if not valid:
        print("No playable clips found in clips/ — add some .mp4 files and restart.")
        return

    cap = cv2.VideoCapture(CAM_INDEX)
    detector = MotionDetector()

    cv2.namedWindow(WINDOW_NAME)

    print("Aura-Cam running. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        intensity, mask = detector.compute_intensity(frame)
        cv2.putText(frame, f"Aura Intensity: {intensity:.2f}%", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.imshow(WINDOW_NAME, frame)

        if detector.should_trigger(intensity):
            captured_frame = frame.copy()
            clip_path = get_random_clip()
            print(f"Triggered! Playing: {clip_path}")
            play_aura_edit(clip_path, captured_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()