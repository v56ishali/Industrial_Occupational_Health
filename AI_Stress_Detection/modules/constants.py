"""Shared stress threshold constants, feature schema, and score/label helpers."""

import numpy as np

STRESS_LOW_MAX = 40.0
STRESS_MODERATE_MAX = 65.0
HEAD_JITTER_TREMOR_THRESHOLD = 2.5

STRESS_LABELS = ("Low Stress", "Moderate", "High Stress")

STRESS_FEATURE_NAMES = [
    "heart_rate",
    "sdnn",
    "rmssd",
    "blink_rate",
    "yawn_frequency",
    "head_jitter",
    "prob_happy",
    "prob_sad",
    "prob_angry",
    "prob_fear",
    "prob_surprise",
    "prob_disgust",
    "prob_neutral",
]

DEFAULT_LIVE_BASELINES = {
    "baevsky_index": 85.0,
    "respiratory_rate": 16.0,
    "gaze_ratio": 0.5,
}


def compute_stress_score(class_probs) -> float:
    """Derive 0-100 stress score from [P(low), P(medium), P(high)]."""
    probs = np.asarray(class_probs, dtype=float)
    score = 100.0 * (probs[1] * 0.5 + probs[2] * 1.0)
    return float(np.clip(score, 0.0, 100.0))


def classify_stress_score(score: float) -> str:
    """Map numeric 0-100 stress score to Low/Moderate/High label."""
    if score <= STRESS_LOW_MAX:
        return STRESS_LABELS[0]
    if score <= STRESS_MODERATE_MAX:
        return STRESS_LABELS[1]
    return STRESS_LABELS[2]


def score_to_class_index(score: float) -> int:
    """Map numeric 0-100 stress score to class index (0=Low, 1=Moderate, 2=High)."""
    if score <= STRESS_LOW_MAX:
        return 0
    if score <= STRESS_MODERATE_MAX:
        return 1
    return 2
