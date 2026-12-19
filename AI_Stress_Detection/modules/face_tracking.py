import numpy as np

class CentroidTracker:
    """
    Centroid Tracker fallback.
    Tracks face centroids over frames. Prepares the codebase for replacement with DeepSORT.
    """
    def __init__(self, max_disappeared=10):
        self.next_object_id = 0
        self.objects = {}       # object_id -> centroid (x, y)
        self.disappeared = {}   # object_id -> count of consecutive frames disappeared
        self.max_disappeared = max_disappeared

    def register(self, centroid):
        """Registers a new object centroid."""
        self.objects[self.next_object_id] = centroid
        self.disappeared[self.next_object_id] = 0
        self.next_object_id += 1
        return self.next_object_id - 1

    def deregister(self, object_id):
        """Deregisters an object ID."""
        if object_id in self.objects:
            del self.objects[object_id]
        if object_id in self.disappeared:
            del self.disappeared[object_id]

    def update(self, rects):
        """
        Updates the tracker with newly detected bounding boxes.
        
        Args:
            rects (list): A list of bounding boxes (x, y, w, h).
            
        Returns:
            dict: Map of object_id -> bounding box (x, y, w, h) for currently tracked objects.
        """
        if len(rects) == 0:
            # Mark existing tracked objects as disappeared
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return {}

        # Compute centroids of new detections
        input_centroids = np.zeros((len(rects), 2), dtype="int")
        input_rects = {}
        for i, (x, y, w, h) in enumerate(rects):
            cX = int(x + w / 2.0)
            cY = int(y + h / 2.0)
            input_centroids[i] = (cX, cY)
            input_rects[i] = (x, y, w, h)

        if len(self.objects) == 0:
            # Register all new centroids
            assigned_ids = {}
            for i in range(len(input_centroids)):
                obj_id = self.register(input_centroids[i])
                assigned_ids[obj_id] = input_rects[i]
            return assigned_ids

        # Grab the set of object IDs and their corresponding centroids
        object_ids = list(self.objects.keys())
        object_centroids = list(self.objects.values())

        # Compute distances between each pair of object centroids and input centroids using numpy broadcasting
        A = np.array(object_centroids)
        B = input_centroids
        # Shape: (M, N) containing L2 Euclidean distances
        D = np.linalg.norm(A[:, np.newaxis, :] - B[np.newaxis, :, :], axis=2)

        # Match detections to existing objects based on minimum distance
        rows = D.min(axis=1).argsort()
        cols = D.argmin(axis=1)[rows]

        used_rows = set()
        used_cols = set()

        assigned_ids = {}
        for (row, col) in zip(rows, cols):
            if row in used_rows or col in used_cols:
                continue

            object_id = object_ids[row]
            self.objects[object_id] = input_centroids[col]
            self.disappeared[object_id] = 0
            assigned_ids[object_id] = input_rects[col]

            used_rows.add(row)
            used_cols.add(col)

        # Handle unmatched existing objects and unmatched new detections
        unused_rows = set(range(0, D.shape[0])).difference(used_rows)
        unused_cols = set(range(0, D.shape[1])).difference(used_cols)

        for row in unused_rows:
            object_id = object_ids[row]
            self.disappeared[object_id] += 1
            if self.disappeared[object_id] > self.max_disappeared:
                self.deregister(object_id)

        for col in unused_cols:
            obj_id = self.register(input_centroids[col])
            assigned_ids[obj_id] = input_rects[col]

        return assigned_ids
