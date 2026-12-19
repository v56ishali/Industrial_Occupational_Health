import cv2
import numpy as np
import time
from AI_Stress_Detection.modules.landmarks import LandmarkExtractor

class BehaviorAnalyzer:
    """
    Advanced Behavioral Profiler.
    Extracts cognitive and somatic stress behaviors:
    - Eye Aspect Ratio (EAR) & Blink Rate.
    - Mouth Aspect Ratio (MAR) & Yawning detection.
    - Pupil Gaze Tracking (estimating horizontal gaze focus left/right/center).
    - Head Pose (Pitch, Yaw, Roll) estimation.
    - Head Micro-Tremor (Jitter Index) to quantify fatigue and muscle tension.
    """
    def __init__(self, ear_threshold=0.20, mar_threshold=0.35, blink_window_seconds=60, yawn_window_seconds=60):
        self.ear_threshold = ear_threshold
        self.mar_threshold = mar_threshold
        self.blink_window_seconds = blink_window_seconds
        self.yawn_window_seconds = yawn_window_seconds
        
        # Per-user 5-second open-eye EAR and closed-mouth MAR baseline calibration
        self.calibration_duration = 5.0
        self.calibration_start_time = None
        self.calibration_ear_samples = []
        self.baseline_ear = None
        self.ear_calibrated = False
        self.mar_calibration_start_time = None
        self.calibration_mar_samples = []
        self.baseline_mar = None
        self.mar_calibrated = False
        
        # Blink and yawn trackers (raw unsmoothed EAR for 1-frame blinks; timestamped MAR for yawns)
        self.eye_closed = False
        self.closed_frame_streak = 0
        self.blink_min_frames = 1
        self.blink_refractory_seconds = 0.25
        self.last_blink_time = -1e9
        self.blink_timestamps = []
        self.total_blinks = 0

        self.yawn_active = False
        self.yawn_timestamps = []
        self.yawn_duration_threshold = 0.8
        self.yawn_cooldown = 3.0
        self.last_yawn_time = -1e9
        self.max_yawn_dropout_frames = 1
        self.yawn_dropout_frames = 0
        self.yawn_counted = False
        self.yawn_start_time = None
        self.total_yawns = 0
        self.yawn_count = 0
        self.ear_ema = None
        self.mar_ema = None
        self.ear_smooth_alpha = 0.55
        self.mar_smooth_alpha = 0.55

        # Gaze tracking state
        self.gaze_direction = "Center"
        self.gaze_ratio = 0.5
        
        # Head pose history buffer for jitter tracking
        self.pose_history = []  # List of (pitch, yaw, roll)
        self.max_history_len = 15
        self.head_jitter = 0.0
        self.jitter_scale = 0.35
        self.last_pose = None
        self.jitter_suppress_threshold = 3.0
        self.pose_step_suppress_threshold = 12.0
        self.eye_asym_suppress_threshold = 0.18

    @staticmethod
    def _normalize_angle_90(angle):
        """Wraps an angle to [-180, 180] and folds it continuously into [-90, 90] to eliminate +/-180 flips."""
        a = ((float(angle) + 180.0) % 360.0) - 180.0
        if a > 90.0:
            a = 180.0 - a
        elif a < -90.0:
            a = -180.0 - a
        return float(a)

    @staticmethod
    def calculate_ear(eye_coords):
        if len(eye_coords) < 6:
            return 0.0
        p2_p6 = np.linalg.norm(eye_coords[1] - eye_coords[5])
        p3_p5 = np.linalg.norm(eye_coords[2] - eye_coords[4])
        p1_p4 = np.linalg.norm(eye_coords[0] - eye_coords[3])
        if p1_p4 == 0:
            return 0.0
        return (p2_p6 + p3_p5) / (2.0 * p1_p4)

    @staticmethod
    def calculate_mar(mouth_coords):
        if len(mouth_coords) < 6:
            return 0.0
        p2_p6 = np.linalg.norm(mouth_coords[1] - mouth_coords[5])
        p3_p5 = np.linalg.norm(mouth_coords[2] - mouth_coords[4])
        p1_p4 = np.linalg.norm(mouth_coords[0] - mouth_coords[3])
        if p1_p4 == 0:
            return 0.0
        return (p2_p6 + p3_p5) / (2.0 * p1_p4)

    def estimate_head_pose(self, coords, width, height):
        image_points = coords[LandmarkExtractor.POSE_LANDMARKS_3D_INDICES].astype(np.float64)
        focal_length = width
        center = (width / 2, height / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float64)
        
        dist_coeffs = np.zeros((4, 1))
        
        success, rvec, tvec = cv2.solvePnP(
            LandmarkExtractor.MODEL_POINTS_3D,
            image_points,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )
        
        if not success:
            return 0.0, 0.0, 0.0
            
        rmat, _ = cv2.Rodrigues(rvec)
        proj_matrix = np.hstack((rmat, tvec))
        _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(proj_matrix)
        
        pitch = self._normalize_angle_90(euler_angles[0, 0])
        yaw = self._normalize_angle_90(euler_angles[1, 0])
        roll = self._normalize_angle_90(euler_angles[2, 0])
        return pitch, yaw, roll

    def track_gaze(self, coords):
        """
        Estimates pupil gaze ratio.
        Computes horizontal pupil position relative to the left and right eye corners.
        If media pipe iris landmarks (468) are not available, it uses the average center of eye contours.
        """
        # Left eye: corner outer = 33, corner inner = 133
        # Left iris center is typically landmark 468 (or average of eye bounds)
        try:
            # Check if landmark 468 exists (Iris model active)
            if len(coords) > 468:
                pupil = coords[468]
            else:
                # Fallback: estimate pupil as average of eye points
                pupil = np.mean(coords[LandmarkExtractor.LEFT_EYE], axis=0)
                
            left_corner = coords[33]
            right_corner = coords[133]
            
            # Horizontal ratio: 0.0 = outer corner (left), 1.0 = inner corner (right)
            eye_vector = right_corner - left_corner
            eye_width = np.linalg.norm(eye_vector)
            
            if eye_width == 0:
                return 0.5, "Center"
                
            # Project pupil onto eye horizontal vector
            pupil_vector = pupil - left_corner
            projection = np.dot(pupil_vector, eye_vector) / (eye_width ** 2)
            
            self.gaze_ratio = float(np.clip(projection, 0.0, 1.0))
            
            # Gaze classification
            if self.gaze_ratio < 0.40:
                self.gaze_direction = "Left"
            elif self.gaze_ratio > 0.60:
                self.gaze_direction = "Right"
            else:
                self.gaze_direction = "Center"
                
        except Exception:
            self.gaze_ratio = 0.5
            self.gaze_direction = "Center"
            
        return self.gaze_ratio, self.gaze_direction

    def calculate_head_jitter(self, pitch, yaw, roll):
        """Calculates head micro-tremor jitter using RMS of the first derivative of pose angles."""
        self.pose_history.append((pitch, yaw, roll))
        if len(self.pose_history) > self.max_history_len:
            self.pose_history.pop(0)
            
        if len(self.pose_history) < 5:
            return 0.0
            
        # First difference (pose velocity)
        velocities = np.diff(np.array(self.pose_history), axis=0)
        # Scaled RMS velocity across all 3 axes so a still frontal head reads near 0-2
        rms_vel = float(np.sqrt(np.mean(velocities ** 2))) * self.jitter_scale
        
        # Apply smooth EMA update
        self.head_jitter = 0.85 * self.head_jitter + 0.15 * rms_vel
        return float(self.head_jitter)

    def update_behavior(self, coords, width, height, occluded=False, timestamp=None):
        """Updates behavioral metrics: raw-EAR blink detection, pose-independent yawn detection, and rigid head pose."""
        current_time = time.time() if timestamp is None else float(timestamp)
        
        # 1. Rigid Head Pose & Jitter Tremor
        pitch, yaw, roll = self.estimate_head_pose(coords, width, height)
        jitter = self.calculate_head_jitter(pitch, yaw, roll)
        pose_step = 0.0
        if self.last_pose is not None:
            pose_step = float(max(
                abs(pitch - self.last_pose[0]),
                abs(yaw - self.last_pose[1]),
                abs(roll - self.last_pose[2]),
            ))
        self.last_pose = (pitch, yaw, roll)
        
        # 2. EAR & MAR raw geometry + guards
        left_eye = coords[LandmarkExtractor.LEFT_EYE]
        right_eye = coords[LandmarkExtractor.RIGHT_EYE]
        left_ear = self.calculate_ear(left_eye)
        right_ear = self.calculate_ear(right_eye)
        raw_ear = float((left_ear + right_ear) / 2.0)
        
        # Use inner lip contour for MAR so closed/talking mouths don't false-trigger; fall back to outer if needed
        inner_mouth = coords[LandmarkExtractor.INNER_MOUTH]
        mouth_width = float(np.linalg.norm(inner_mouth[0] - inner_mouth[3]))
        if mouth_width > 5.0:
            raw_mar = float(self.calculate_mar(inner_mouth))
        else:
            outer_mouth = coords[LandmarkExtractor.MOUTH]
            mouth_width = float(np.linalg.norm(outer_mouth[0] - outer_mouth[3]))
            raw_mar = float(self.calculate_mar(outer_mouth))
        inter_eye_dist = float(np.linalg.norm(coords[33] - coords[263]))
        
        blink_suppressed = bool(
            occluded
            or jitter > self.jitter_suppress_threshold
            or pose_step > self.pose_step_suppress_threshold
            or abs(left_ear - right_ear) > self.eye_asym_suppress_threshold
            or inter_eye_dist < 15.0
            or abs(yaw) > 45.0
            or abs(pitch) > 40.0
        )
        # Yawn detection must NOT be blocked by head jitter or pose guard; require only tracked face & unoccluded mouth
        mouth_occluded = bool(occluded or mouth_width <= 5.0)
        yawn_suppressed = bool(mouth_occluded or inter_eye_dist < 15.0)
        
        if blink_suppressed:
            # Reset in-progress blink state on occlusion/high motion
            self.eye_closed = False
            self.closed_frame_streak = 0
        else:
            # Per-user 5-second open-eye EAR baseline calibration -> threshold = 85% of baseline
            if not self.ear_calibrated:
                if self.calibration_start_time is None:
                    self.calibration_start_time = current_time
                if raw_ear > 0.14:
                    self.calibration_ear_samples.append(raw_ear)
                if (current_time - self.calibration_start_time >= self.calibration_duration) and len(self.calibration_ear_samples) >= 5:
                    self.baseline_ear = float(np.median(self.calibration_ear_samples))
                    self.ear_threshold = float(np.clip(0.85 * self.baseline_ear, 0.14, 0.30))
                    self.ear_calibrated = True

            self.ear_ema = raw_ear if self.ear_ema is None else (
                self.ear_smooth_alpha * raw_ear + (1.0 - self.ear_smooth_alpha) * self.ear_ema
            )
            
            # Raw (unsmoothed) EAR blink detection: dip (< ear_threshold for >= 1 frame) then recover + 0.25s refractory
            if raw_ear < self.ear_threshold:
                self.closed_frame_streak += 1
                if self.closed_frame_streak >= self.blink_min_frames:
                    self.eye_closed = True
            else:
                if self.eye_closed:
                    if (current_time - self.last_blink_time) >= self.blink_refractory_seconds:
                        self.total_blinks += 1
                        self.blink_timestamps.append(current_time)
                        self.last_blink_time = current_time
                self.eye_closed = False
                self.closed_frame_streak = 0

        yawning = False
        mouth_above_yawn_thresh = False
        if yawn_suppressed:
            self.yawn_active = False
            self.yawn_start_time = None
            self.yawn_dropout_frames = 0
            self.yawn_counted = False
            mar = self.mar_ema if self.mar_ema is not None else raw_mar
        else:
            # Per-user 5-second closed-mouth MAR baseline calibration -> yawn threshold = baseline + 0.25
            if not self.mar_calibrated:
                if self.mar_calibration_start_time is None:
                    self.mar_calibration_start_time = current_time
                if raw_mar < 0.35:
                    self.calibration_mar_samples.append(raw_mar)
                if (current_time - self.mar_calibration_start_time >= self.calibration_duration) and len(self.calibration_mar_samples) >= 5:
                    self.baseline_mar = float(np.median(self.calibration_mar_samples))
                    self.mar_threshold = float(self.baseline_mar + 0.25)
                    self.mar_calibrated = True

            self.mar_ema = raw_mar if self.mar_ema is None else (
                self.mar_smooth_alpha * raw_mar + (1.0 - self.mar_smooth_alpha) * self.mar_ema
            )
            mar = float(self.mar_ema)

            # Timestamped yawn detection: open >= 0.8s, tolerate 1-frame dropout, 3.0s cooldown between yawns
            mouth_above_yawn_thresh = raw_mar > self.mar_threshold
            if mouth_above_yawn_thresh:
                self.yawn_dropout_frames = 0
                if not self.yawn_active and (current_time - self.last_yawn_time >= self.yawn_cooldown):
                    self.yawn_active = True
                    self.yawn_start_time = current_time
                    self.yawn_counted = False
                if self.yawn_active and self.yawn_start_time is not None and (current_time - self.yawn_start_time >= self.yawn_duration_threshold):
                    yawning = True
                    if not self.yawn_counted:
                        self.total_yawns += 1
                        self.yawn_timestamps.append(current_time)
                        self.yawn_counted = True
                    self.last_yawn_time = current_time
            else:
                if self.yawn_active:
                    self.yawn_dropout_frames += 1
                    if self.yawn_dropout_frames <= self.max_yawn_dropout_frames:
                        if self.yawn_start_time is not None and (current_time - self.yawn_start_time >= self.yawn_duration_threshold):
                            yawning = True
                            if not self.yawn_counted:
                                self.total_yawns += 1
                                self.yawn_timestamps.append(current_time)
                                self.yawn_counted = True
                            self.last_yawn_time = current_time
                    else:
                        if self.yawn_counted:
                            self.last_yawn_time = current_time
                        self.yawn_active = False
                        self.yawn_start_time = None
                        self.yawn_dropout_frames = 0
                        self.yawn_counted = False

        self.yawn_count = self.total_yawns
                
        self.blink_timestamps = [t for t in self.blink_timestamps if current_time - t <= self.blink_window_seconds]
        blink_rate = len(self.blink_timestamps) * (60.0 / self.blink_window_seconds)
        self.yawn_timestamps = [t for t in self.yawn_timestamps if current_time - t <= self.yawn_window_seconds]
        yawn_frequency = len(self.yawn_timestamps) * (60.0 / self.yawn_window_seconds)
        
        # 3. Pupil Gaze Focus
        gaze_ratio, gaze_dir = self.track_gaze(coords)
        
        return {
            "ear": raw_ear,
            "ear_ema": float(self.ear_ema) if self.ear_ema is not None else raw_ear,
            "ear_threshold": self.ear_threshold,
            "baseline_ear": self.baseline_ear,
            "ear_calibrated": self.ear_calibrated,
            "blink_rate": blink_rate,
            "blink_count": self.total_blinks,
            "total_blinks": self.total_blinks,
            "mar": mar,
            "raw_mar": raw_mar,
            "mar_threshold": self.mar_threshold,
            "baseline_mar": self.baseline_mar,
            "mar_calibrated": self.mar_calibrated,
            "mouth_open": mouth_above_yawn_thresh,
            "yawning_detected": bool(yawning or self.yawn_active),
            "yawn_frequency": yawn_frequency,
            "yawn_count": self.total_yawns,
            "total_yawns": self.total_yawns,
            "pitch": pitch,
            "yaw": yaw,
            "roll": roll,
            "head_jitter": jitter,
            "gaze_ratio": gaze_ratio,
            "gaze_direction": gaze_dir,
            "tracking_suppressed": blink_suppressed,
            "yawn_suppressed": yawn_suppressed,
        }
