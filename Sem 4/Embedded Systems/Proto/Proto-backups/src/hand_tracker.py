import os
import cv2
import numpy as np
import mediapipe as mp
import urllib.request
from pathlib import Path
from typing import Optional, Tuple, List

try:
    from . import config
except ImportError:
    import config

# Standard 21-landmark MediaPipe Hand Skeleton Connections
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index finger
    (5, 9), (9, 10), (10, 11), (11, 12),   # Middle finger
    (9, 13), (13, 14), (14, 15), (15, 16), # Ring finger
    (13, 17), (17, 18), (18, 19), (19, 20),# Pinky finger
    (0, 17)                                # Palm base
]

TASK_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"


class HandTracker:
    """
    Universal MediaPipe Hand Tracker compatible with both:
    - Legacy MediaPipe (v0.10.x with mp.solutions.hands)
    - Modern MediaPipe (v1.0.x+ with mediapipe.tasks.python.vision.HandLandmarker)
    
    Provides translation- and scale-invariant 63-dimensional normalized feature vectors.
    """
    def __init__(
        self,
        max_num_hands: int = config.MAX_NUM_HANDS,
        min_detection_confidence: float = config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence: float = config.MIN_TRACKING_CONFIDENCE,
    ):
        self.use_tasks_api = False
        self.task_model_path = config.MODELS_DIR / "hand_landmarker.task"

        # Check if legacy mp.solutions is available
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=max_num_hands,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence,
            )
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles
        else:
            # Modern MediaPipe 1.0+ Tasks API fallback
            self.use_tasks_api = True
            self._init_tasks_api(max_num_hands, min_detection_confidence, min_tracking_confidence)

    def _init_tasks_api(self, max_num_hands: int, min_detection_conf: float, min_tracking_conf: float):
        """Initializes the MediaPipe Tasks HandLandmarker detector."""
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision

        # Ensure model asset exists, downloading if necessary
        if not self.task_model_path.exists() or self.task_model_path.stat().st_size == 0:
            print(f"[INFO] Downloading official MediaPipe HandLandmarker model asset...")
            config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
            try:
                urllib.request.urlretrieve(TASK_MODEL_URL, self.task_model_path)
                print(f"[SUCCESS] Downloaded model to: {self.task_model_path}")
            except Exception as e:
                raise RuntimeError(
                    f"[ERROR] Could not download hand_landmarker.task model: {e}\n"
                    f"Please download it manually: wget -O {self.task_model_path} {TASK_MODEL_URL}"
                )

        model_bytes = self.task_model_path.read_bytes()
        base_options = python.BaseOptions(model_asset_buffer=model_bytes)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_conf,
            min_tracking_confidence=min_tracking_conf,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def process_frame(self, frame_bgr: np.ndarray) -> Tuple[Optional[np.ndarray], Optional[Tuple[int, int, int, int]], any]:
        """
        Process a single BGR camera frame.
        
        Returns:
            - normalized_features: 1D numpy array of 63 normalized coordinates (or None if no hand)
            - bbox: (x_min, y_min, x_max, y_max) in pixel coordinates (or None)
            - raw_landmarks: list of landmarks for drawing
        """
        h, w, _ = frame_bgr.shape
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        landmarks_list = None

        if not self.use_tasks_api:
            # Legacy mp.solutions API
            frame_rgb.flags.writeable = False
            results = self.hands.process(frame_rgb)
            frame_rgb.flags.writeable = True

            if not results.multi_hand_landmarks:
                return None, None, None

            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks_list = hand_landmarks.landmark
            draw_target = hand_landmarks
        else:
            # Modern MediaPipe Tasks API
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
            results = self.detector.detect(mp_image)

            if not results.hand_landmarks:
                return None, None, None

            landmarks_list = results.hand_landmarks[0]
            draw_target = landmarks_list

        # Extract 21 landmarks (x, y, z)
        coords = []
        x_pixels, y_pixels = [], []
        for lm in landmarks_list:
            coords.append([lm.x, lm.y, lm.z])
            x_pixels.append(int(lm.x * w))
            y_pixels.append(int(lm.y * h))

        coords = np.array(coords, dtype=np.float32)  # Shape (21, 3)

        # 1. Translation Invariance: Shift wrist (landmark 0) to origin (0, 0, 0)
        wrist = coords[0]
        relative_coords = coords - wrist

        # 2. Scale Invariance: Divide by max Euclidean distance from the wrist
        distances = np.linalg.norm(relative_coords, axis=1)
        max_dist = np.max(distances)
        if max_dist > 1e-6:
            normalized_coords = relative_coords / max_dist
        else:
            normalized_coords = relative_coords

        # Flatten into 1D feature vector of length 63
        features = normalized_coords.flatten()

        # Compute bounding box with padding
        padding = 20
        x_min = max(0, min(x_pixels) - padding)
        y_min = max(0, min(y_pixels) - padding)
        x_max = min(w, max(x_pixels) + padding)
        y_max = min(h, max(y_pixels) + padding)
        bbox = (x_min, y_min, x_max, y_max)

        return features, bbox, draw_target

    def draw_landmarks(self, frame_bgr: np.ndarray, landmarks) -> None:
        """Draws skeletal hand connections and landmark joints on frame."""
        if landmarks is None:
            return

        if not self.use_tasks_api and hasattr(self, "mp_drawing"):
            self.mp_drawing.draw_landmarks(
                frame_bgr,
                landmarks,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing_styles.get_default_hand_landmarks_style(),
                self.mp_drawing_styles.get_default_hand_connections_style(),
            )
        else:
            # Standalone OpenCV drawing (works for MediaPipe Tasks and fallbacks)
            h, w, _ = frame_bgr.shape
            raw_list = landmarks if isinstance(landmarks, list) else getattr(landmarks, "landmark", [])
            if not raw_list:
                return

            pts = [(int(lm.x * w), int(lm.y * h)) for lm in raw_list]

            # Draw bones
            for start_idx, end_idx in HAND_CONNECTIONS:
                if start_idx < len(pts) and end_idx < len(pts):
                    cv2.line(frame_bgr, pts[start_idx], pts[end_idx], (0, 255, 128), 2, cv2.LINE_AA)

            # Draw joints
            for x, y in pts:
                cv2.circle(frame_bgr, (x, y), 5, (0, 165, 255), -1, cv2.LINE_AA)
                cv2.circle(frame_bgr, (x, y), 2, (255, 255, 255), -1, cv2.LINE_AA)

    def close(self):
        if not self.use_tasks_api and hasattr(self, "hands"):
            self.hands.close()
        elif self.use_tasks_api and hasattr(self, "detector"):
            self.detector.close()
