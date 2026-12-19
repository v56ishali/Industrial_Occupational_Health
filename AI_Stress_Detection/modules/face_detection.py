import cv2
import numpy as np
import time
import os
import urllib.request

# Check for MediaPipe Tasks API availability
try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    HAS_MEDIAPIPE_TASKS = True
except (ImportError, AttributeError):
    HAS_MEDIAPIPE_TASKS = False

class TasksFaceLandmarks:
    """Wrapper to make MediaPipe Tasks landmarks compatible with legacy Solutions format."""
    def __init__(self, landmarks):
        self.landmark = landmarks

class MockLandmark:
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z

class FaceDetector:
    """
    Face Detector module wrapper.
    Uses the new MediaPipe Tasks API FaceLandmarker to extract 468 3D facial landmarks.
    Automatically downloads the model file if missing.
    Falls back to Haar Cascade if MediaPipe is not supported.
    """
    def __init__(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        self.use_fallback = not HAS_MEDIAPIPE_TASKS
        self.landmarker = None
        self.face_cascade = None
        
        if HAS_MEDIAPIPE_TASKS:
            try:
                # Resolve local model path
                current_dir = os.path.dirname(os.path.abspath(__file__))
                parent_dir = os.path.dirname(current_dir)
                model_dir = os.path.join(parent_dir, "models")
                os.makedirs(model_dir, exist_ok=True)
                model_path = os.path.join(model_dir, "face_landmarker.task")
                
                # Download model file if not present
                if not os.path.exists(model_path):
                    print("FaceDetector: Model file missing. Downloading face_landmarker.task...")
                    model_url = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
                    urllib.request.urlretrieve(model_url, model_path)
                    print("FaceDetector: Download complete!")
                
                # Initialize Landmarker
                base_options = python.BaseOptions(model_asset_path=model_path)
                options = vision.FaceLandmarkerOptions(
                    base_options=base_options,
                    output_face_blendshapes=True,
                    output_facial_transformation_matrixes=True,
                    num_faces=1
                )
                self.landmarker = vision.FaceLandmarker.create_from_options(options)
                print("FaceDetector: Successfully initialized MediaPipe Tasks Face Landmarker.")
            except Exception as e:
                print(f"FaceDetector: MediaPipe Tasks initialization failed: {e}. Switching to Haar Cascade.")
                self.use_fallback = True
                
        if self.use_fallback:
            # Fallback to Haar Cascade
            current_dir = os.path.dirname(os.path.abspath(__file__))
            cascade_path = os.path.join(os.path.dirname(current_dir), 'haarcascade_frontalface_default.xml')
            if not os.path.exists(cascade_path):
                cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')
                
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                print(f"FaceDetector: Warning! Haar Cascade failed to load from {cascade_path}")
            else:
                print(f"FaceDetector: Loaded Haar Cascade from {cascade_path}")
                
        self.phase = 0.0

    def detect_face(self, frame):
        """
        Detects a face in the frame using the active backend.
        
        Args:
            frame (numpy.ndarray): BGR image frame from webcam.
            
        Returns:
            bbox (tuple): Bounding box (x, y, w, h) or None if no face detected.
            face_crop (numpy.ndarray): Cropped face image or None.
            face_landmarks (object): Face landmarks object or None.
        """
        if frame is None:
            return None, None, None
            
        h, w, _ = frame.shape
        
        if not self.use_fallback and self.landmarker is not None:
            try:
                # Convert BGR frame to MediaPipe Image object
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                
                # Detect landmarks
                results = self.landmarker.detect(mp_image)
                
                if results.face_landmarks:
                    face_landmarks_list = results.face_landmarks[0]
                    
                    # Convert to legacy wrapper format
                    wrapped_landmarks = TasksFaceLandmarks(face_landmarks_list)
                    
                    # Calculate bounding box
                    x_coords = [lm.x for lm in face_landmarks_list]
                    y_coords = [lm.y for lm in face_landmarks_list]
                    
                    x_min = int(min(x_coords) * w)
                    x_max = int(max(x_coords) * w)
                    y_min = int(min(y_coords) * h)
                    y_max = int(max(y_coords) * h)
                    
                    # Add padding
                    pad_w = int((x_max - x_min) * 0.15)
                    pad_h = int((y_max - y_min) * 0.15)
                    
                    x_min = max(0, x_min - pad_w)
                    y_min = max(0, y_min - pad_h)
                    x_max = min(w, x_max + pad_w)
                    y_max = min(h, y_max + pad_h)
                    
                    bbox = (x_min, y_min, x_max - x_min, y_max - y_min)
                    face_crop = frame[y_min:y_max, x_min:x_max]
                    
                    return bbox, face_crop, wrapped_landmarks
            except Exception as e:
                print(f"FaceDetector: MediaPipe error during inference ({e}). Falling back.")
                self.use_fallback = True

        # Fallback to Haar Cascade
        if self.face_cascade is not None:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                faces = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)
                x, y, fw, fh = faces[0]
                bbox = (x, y, fw, fh)
                face_crop = frame[y:y+fh, x:x+fw]
                
                # Fit geometric mock mesh landmarks
                landmarks = self._fit_geometric_landmarks(x, y, fw, fh, w, h)
                return bbox, face_crop, landmarks
                
        return None, None, None

    def _fit_geometric_landmarks(self, fx, fy, fw, fh, img_w, img_h):
        """Fits a set of 468 mock landmark points geometrically inside the face box (fallback only)."""
        self.phase += 0.1
        noise = np.sin(self.phase) * 0.002
        
        forehead_rel = [
            (0.5, 0.15), (0.4, 0.15), (0.3, 0.17), (0.2, 0.20),
            (0.6, 0.15), (0.7, 0.17), (0.8, 0.20), (0.5, 0.22)
        ]
        
        left_eye_rel = [
            (0.32, 0.40), (0.36, 0.38 + noise), (0.42, 0.38 + noise),
            (0.45, 0.40), (0.42, 0.42 - noise), (0.36, 0.42 - noise)
        ]
        right_eye_rel = [
            (0.55, 0.40), (0.58, 0.38 + noise), (0.64, 0.38 + noise),
            (0.68, 0.40), (0.64, 0.42 - noise), (0.58, 0.42 - noise)
        ]
        
        left_cheek_rel = [
            (0.30, 0.58), (0.28, 0.62), (0.32, 0.65), (0.35, 0.62)
        ]
        right_cheek_rel = [
            (0.70, 0.58), (0.72, 0.62), (0.68, 0.65), (0.65, 0.62)
        ]
        
        mouth_rel = [
            (0.38, 0.75), (0.45, 0.72 - noise), (0.55, 0.72 - noise),
            (0.62, 0.75), (0.55, 0.78 + noise), (0.45, 0.78 + noise)
        ]
        
        pose_rel_map = {
            1: (0.5, 0.52),           # Nose tip
            168: (0.5, 0.36),         # Nose bridge / glabella
            33: (0.32, 0.40),         # Left eye corner
            263: (0.68, 0.40),        # Right eye corner
            54: (0.28, 0.17),         # Left forehead / temple
            284: (0.72, 0.17)         # Right forehead / temple
        }
        
        from AI_Stress_Detection.modules.landmarks import LandmarkExtractor
        landmark_list = [MockLandmark(0.5, 0.5) for _ in range(468)]
        
        def set_landmark(idx, rel_x, rel_y):
            abs_x = fx + rel_x * fw
            abs_y = fy + rel_y * fh
            landmark_list[idx] = MockLandmark(abs_x / img_w, abs_y / img_h)
            
        for i, idx in enumerate(LandmarkExtractor.FOREHEAD_ROI[:len(forehead_rel)]):
            set_landmark(idx, forehead_rel[i][0], forehead_rel[i][1])
        for i, idx in enumerate(LandmarkExtractor.LEFT_EYE):
            set_landmark(idx, left_eye_rel[i][0], left_eye_rel[i][1])
        for i, idx in enumerate(LandmarkExtractor.RIGHT_EYE):
            set_landmark(idx, right_eye_rel[i][0], right_eye_rel[i][1])
        for i, idx in enumerate(LandmarkExtractor.LEFT_CHEEK_ROI[:len(left_cheek_rel)]):
            set_landmark(idx, left_cheek_rel[i][0], left_cheek_rel[i][1])
        for i, idx in enumerate(LandmarkExtractor.RIGHT_CHEEK_ROI[:len(right_cheek_rel)]):
            set_landmark(idx, right_cheek_rel[i][0], right_cheek_rel[i][1])
        for i, idx in enumerate(LandmarkExtractor.MOUTH):
            set_landmark(idx, mouth_rel[i][0], mouth_rel[i][1])
        for idx, rel in pose_rel_map.items():
            set_landmark(idx, rel[0], rel[1])
            
        return TasksFaceLandmarks(landmark_list)

    def close(self):
        if self.landmarker is not None:
            self.landmarker.close()
