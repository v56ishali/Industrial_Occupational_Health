import cv2
import numpy as np

class LandmarkExtractor:
    """
    Landmark Extractor.
    Extracts key indices from MediaPipe Face Mesh for eye, mouth, cheeks, and forehead ROIs.
    """
    
    # MediaPipe Face Mesh standard landmark indices
    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [263, 387, 385, 362, 380, 373]
    
    # Outer mouth landmarks
    MOUTH = [61, 37, 267, 291, 314, 84]
    # Inner mouth aperture landmarks for accurate MAR (left corner, upper-left, upper-right, right corner, lower-right, lower-left)
    INNER_MOUTH = [78, 82, 312, 308, 317, 87]
    
    # Forehead landmarks (ROI for rPPG)
    FOREHEAD_ROI = [10, 109, 67, 103, 54, 284, 332, 297, 338]
    
    # Cheek landmarks (ROI for rPPG)
    LEFT_CHEEK_ROI = [118, 117, 119, 120, 121, 142]
    RIGHT_CHEEK_ROI = [347, 346, 348, 349, 350, 371]
    
    # Standard 3D head model points for rigid pose estimation (solvePnP)
    # Uses rigid upper-face skull landmarks only (excludes jaw/mouth so yawns/speech don't distort pose):
    # Nose tip (1), Nose bridge (168), Left eye corner (33), Right eye corner (263),
    # Left forehead/temple (54), Right forehead/temple (284)
    MODEL_POINTS_3D = np.array([
        (0.0, 0.0, 0.0),             # Nose tip (landmark 1)
        (0.0, 175.0, -50.0),         # Nose bridge / glabella (landmark 168)
        (-225.0, 170.0, -135.0),     # Left eye corner (landmark 33)
        (225.0, 170.0, -135.0),      # Right eye corner (landmark 263)
        (-260.0, 340.0, -180.0),     # Left forehead / temple (landmark 54)
        (260.0, 340.0, -180.0)       # Right forehead / temple (landmark 284)
    ], dtype=np.float32)
    
    # Corresponding rigid landmark indices on Face Mesh
    POSE_LANDMARKS_3D_INDICES = [1, 168, 33, 263, 54, 284]

    @staticmethod
    def get_coords(landmarks, width, height):
        """Converts raw landmarks list to a numpy array of (x, y) coordinates."""
        coords = np.zeros((len(landmarks.landmark), 2), dtype=np.int32)
        for i, lm in enumerate(landmarks.landmark):
            coords[i] = [int(lm.x * width), int(lm.y * height)]
        return coords

    @staticmethod
    def get_roi_pixels(frame, coords, landmark_indices):
        """
        Gets pixel values inside a convex hull ROI defined by landmark indices.
        
        Args:
            frame (numpy.ndarray): Frame from camera.
            coords (numpy.ndarray): Scaled landmark coordinates.
            landmark_indices (list): Indices of landmarks defining the ROI boundary.
            
        Returns:
            mean_rgb (numpy.ndarray): Mean BGR/RGB values or None if ROI is empty.
            mask (numpy.ndarray): Binary mask of the ROI.
        """
        h, w, _ = frame.shape
        mask = np.zeros((h, w), dtype=np.uint8)
        
        points = coords[landmark_indices]
        cv2.fillConvexPoly(mask, points, 255)
        
        # Calculate mean color inside mask
        mean_val = cv2.mean(frame, mask=mask)[:3]
        return mean_val, mask
