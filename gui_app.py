import os
import sys
import csv
import time
import cv2
import numpy as np
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Add subfolder to sys.path to allow resolving modules
project_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AI_Stress_Detection")
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

# Import AI modules
from AI_Stress_Detection.modules.face_detection import FaceDetector
from AI_Stress_Detection.modules.face_tracking import CentroidTracker
from AI_Stress_Detection.modules.landmarks import LandmarkExtractor
from AI_Stress_Detection.modules.behavior import BehaviorAnalyzer
from AI_Stress_Detection.modules.rppg import RPPGAnalyzer
from AI_Stress_Detection.modules.emotion import EmotionRecognizer
from AI_Stress_Detection.modules.stress_prediction import StressPredictor
from AI_Stress_Detection.modules.explainability import ExplainabilityEngine
from AI_Stress_Detection.modules.constants import (
    STRESS_LABELS,
    STRESS_LOW_MAX,
    STRESS_MODERATE_MAX,
    classify_stress_score,
)

# ReportLab imports for generating the PDF report
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

class StressMonitorApp:
    """
    Advanced Autonomic & Affective Stress Profiler.
    Standalone CustomTkinter application containing:
    - Video overlays (red facial landmarks, green bounding box).
    - Autonomic physiological metrics (CHROM rPPG, Breathing Rate, Baevsky index).
    - Cognitive eye-gaze tracking & Micro-tremors somatic metrics.
    - Russell's 2D Circumplex Model of Affect (Valence-Arousal grid).
    - Custom SHAP Force Plot displaying feature contributions.
    - Natural language clinical diagnostic narratives.
    - Detailed multi-page PDF Report with embedded waveform charts.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("AI-Based Non-Contact Autonomic & Affective Stress Profiler")
        self.root.geometry("1240x646")
        self.root.resizable(True, True)
        
        # Configure layout themes matching the light/soft-blue accent screenshot
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.root.configure(fg_color="#ebebeb")
        
        # Instantiate AI Pipeline Modules
        self.face_detector = FaceDetector()
        self.tracker = CentroidTracker()
        self.behavior = BehaviorAnalyzer()
        self.rppg = RPPGAnalyzer()
        self.emotion = EmotionRecognizer()
        self.stress = StressPredictor()
        self.explain = ExplainabilityEngine()
        
        # Session metrics state for PDF report generation
        self.employee_id = "Employee_001"
        self.start_time = time.time()
        self.bpm_history = []
        self.resp_history = []
        self.si_history = []
        self.rmssd_history = []
        self.sdnn_history = []
        self.hrv_valid_timestamps = []
        self.stress_score_history = []
        self.valence_history = []
        self.arousal_history = []
        self.blink_count = 0
        self.yawn_count = 0
        self.gaze_deviations = 0
        self.head_jitters = []
        self.dominant_emotions = []
        self.no_face_start_time = None
        self.smoothed_stress_score = None
        self.stress_ema_alpha = 0.2
        self.last_stable_emotion_probs = None
        self.hr_quality_history = []
        self.rppg_simulated_history = []
        self.live_bpm_history = []
        self.hr_good_bpm_history = []
        self.blink_rate_history = []
        self.yawn_rate_history = []
        self.shap_contributions_history = []
        self.last_live_hr_quality = None

        # Debug CSV telemetry logger for tuning on real webcam runs
        self.debug_csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_telemetry.csv")
        self._debug_csv_file = open(self.debug_csv_path, mode="w", newline="", encoding="utf-8")
        self._debug_csv_writer = csv.writer(self._debug_csv_file)
        self._debug_csv_writer.writerow(
            ["timestamp", "ear", "mar", "guard_state", "blink_count", "yawn_count", "bpm", "ibis", "filtered_ibis", "sdnn", "rmssd"]
        )
        self._debug_csv_file.flush()
        
        # Active camera capture state (Windows DirectShow backend with frame read verification)
        self.cap = None
        
        # Always prioritize Index 0 first (which is the primary physical built-in webcam on Windows)
        # Even if it is returning a black frame (due to closed shutter or darkness), it is the real physical camera!
        cap0 = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if cap0.isOpened():
            ret, frame = cap0.read()
            if ret and frame is not None:
                self.cap = cap0
                print("FaceDetector: Bound to primary physical camera at Index 0 (DSHOW backend).")
                
        if self.cap is None:
            # Fallback to Index 0 with default backend
            cap0 = cv2.VideoCapture(0)
            if cap0.isOpened():
                ret, frame = cap0.read()
                if ret and frame is not None:
                    self.cap = cap0
                    print("FaceDetector: Bound to primary physical camera at Index 0 (default backend).")
                    
        # If Index 0 is completely unavailable, scan other indices (virtual/secondary cameras)
        if self.cap is None:
            for index in [1, 2]:
                cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        self.cap = cap
                        print(f"FaceDetector: Fallback to secondary camera at Index {index}")
                        break
                    cap.release()
                    
        if self.cap is None:
            # Absolute fallback
            self.cap = cv2.VideoCapture(0)
            print("FaceDetector: Absolute fallback camera at Index 0 initialized")
            
        self.camera_active = self.cap.isOpened()
        
        # Build UI Elements
        self._build_ui()
        
        # Start update loop
        self.update_app()

    def _build_ui(self):
        # 1. Left Frame (Video Feed + Somatosensory + Dominant Facial Expression)
        self.left_frame = ctk.CTkFrame(self.root, width=380, height=606, fg_color="#f3f4f6", corner_radius=10, border_width=1, border_color="#d1d5db")
        self.left_frame.place(x=10, y=10)
        
        self.video_title = ctk.CTkLabel(self.left_frame, text="Real-time Face Landmarks Overlay", font=ctk.CTkFont(family="Inter", size=13, weight="bold"), text_color="#374151")
        self.video_title.place(x=12, y=8)
        
        # Label to display raw video frames
        self.video_label = ctk.CTkLabel(self.left_frame, text="Starting camera stream...", width=356, height=270)
        self.video_label.place(x=12, y=34)
        
        # Gaze & Somatosensory Card (fills lower left column cleanly without duplicate emotion block)
        self.somato_card = ctk.CTkFrame(self.left_frame, width=356, height=270, fg_color="#ebebeb", corner_radius=8)
        self.somato_card.place(x=12, y=322)
        
        self.somato_title = ctk.CTkLabel(self.somato_card, text="Gaze & Head Steadiness", font=ctk.CTkFont(family="Inter", size=13, weight="bold"), text_color="#1f2937")
        self.somato_title.place(x=14, y=14)
        
        self.gaze_lbl = ctk.CTkLabel(self.somato_card, text="Cognitive Gaze Focus: Center", font=ctk.CTkFont(family="Inter", size=12), text_color="#374151")
        self.gaze_lbl.place(x=14, y=50)
        
        self.gaze_ratio_lbl = ctk.CTkLabel(self.somato_card, text="Gaze Ratio: 0.50", font=ctk.CTkFont(family="Inter", size=12), text_color="#374151")
        self.gaze_ratio_lbl.place(x=14, y=84)
        
        self.tremor_lbl = ctk.CTkLabel(self.somato_card, text="Head Tremor Jitter Index: 0.00", font=ctk.CTkFont(family="Inter", size=12), text_color="#374151")
        self.tremor_lbl.place(x=14, y=118)
        
        self.status_label = ctk.CTkLabel(self.somato_card, text="Camera Active", font=ctk.CTkFont(family="Inter", size=12, weight="bold"), text_color="#10b981")
        self.status_label.place(x=14, y=166)

        self.guard_label = ctk.CTkLabel(self.somato_card, text="Guard: Active", font=ctk.CTkFont(family="Inter", size=12, weight="bold"), text_color="#10b981")
        self.guard_label.place(x=185, y=166)
        
        # 2. Middle Frame (Hero Stress Score + Grouped Metrics Cards)
        self.mid_frame = ctk.CTkFrame(self.root, width=356, height=606, fg_color="#f9fafb", corner_radius=10, border_width=1, border_color="#d1d5db")
        self.mid_frame.place(x=400, y=10)
        
        self.metrics_card = ctk.CTkFrame(self.mid_frame, width=340, height=590, fg_color="#ebebeb", corner_radius=8)
        self.metrics_card.place(x=8, y=8)

        # Hero Stress Score Card (Most Prominent)
        self.stress_hero_card = ctk.CTkFrame(self.metrics_card, width=324, height=120, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#cbd5e1")
        self.stress_hero_card.place(x=8, y=6)

        self.stress_hero_title = ctk.CTkLabel(self.stress_hero_card, text="STRESS SCORE", font=ctk.CTkFont(family="Inter", size=10, weight="bold"), text_color="#64748b")
        self.stress_hero_title.place(x=12, y=6)

        self.score_label = ctk.CTkLabel(self.stress_hero_card, text="-- / 100", font=ctk.CTkFont(family="Inter", size=25, weight="bold"), text_color="#16a34a")
        self.score_label.place(x=12, y=24)

        self.level_label = ctk.CTkLabel(self.stress_hero_card, text="Low Stress", font=ctk.CTkFont(family="Inter", size=15, weight="bold"), text_color="#16a34a")
        self.level_label.place(x=185, y=30)

        # Colored status bar directly under score & level (green / amber / red)
        self.stress_status_bar = ctk.CTkFrame(self.stress_hero_card, width=300, height=9, corner_radius=4, fg_color="#d97706")
        self.stress_status_bar.place(x=12, y=66)

        # One plain-language line under the status bar
        self.score_summary_lbl = ctk.CTkLabel(
            self.stress_hero_card,
            text="Waiting for face tracking to summarize status",
            font=ctk.CTkFont(family="Inter", size=11),
            text_color="#334155",
            anchor="w",
            justify="left",
            wraplength=300,
        )
        self.score_summary_lbl.place(x=12, y=80)

        # Group 1: Expression
        self.expr_section_card = ctk.CTkFrame(self.metrics_card, width=324, height=60, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#e2e8f0")
        self.expr_section_card.place(x=8, y=132)

        ctk.CTkLabel(self.expr_section_card, text="EXPRESSION", font=ctk.CTkFont(family="Inter", size=10, weight="bold"), text_color="#0369a1").place(x=12, y=3)
        self.emotion_label = ctk.CTkLabel(self.expr_section_card, text="Dominant: Neutral", font=ctk.CTkFont(family="Inter", size=12, weight="bold"), text_color="#0f172a")
        self.emotion_label.place(x=12, y=20)
        self.affect_label = ctk.CTkLabel(self.expr_section_card, text="Valence: 0.00  |  Arousal: 0.00", font=ctk.CTkFont(family="Inter", size=11), text_color="#475569")
        self.affect_label.place(x=12, y=39)

        # Group 2: Fatigue
        self.fatigue_section_card = ctk.CTkFrame(self.metrics_card, width=324, height=58, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#e2e8f0")
        self.fatigue_section_card.place(x=8, y=198)

        ctk.CTkLabel(self.fatigue_section_card, text="FATIGUE", font=ctk.CTkFont(family="Inter", size=10, weight="bold"), text_color="#0369a1").place(x=12, y=3)
        self.blink_label = ctk.CTkLabel(self.fatigue_section_card, text="Blinks: 0 (rate 0.0/min)", font=ctk.CTkFont(family="Inter", size=11), text_color="#334155")
        self.blink_label.place(x=12, y=20)
        self.yawn_label = ctk.CTkLabel(self.fatigue_section_card, text="Yawns: 0 (rate 0.0/min)", font=ctk.CTkFont(family="Inter", size=11), text_color="#334155")
        self.yawn_label.place(x=12, y=38)

        # Group 3: Pulse (experimental)
        self.pulse_section_card = ctk.CTkFrame(self.metrics_card, width=324, height=112, fg_color="#ffffff", corner_radius=8, border_width=1, border_color="#e2e8f0")
        self.pulse_section_card.place(x=8, y=262)

        ctk.CTkLabel(self.pulse_section_card, text="PULSE (experimental)", font=ctk.CTkFont(family="Inter", size=10, weight="bold"), text_color="#0369a1").place(x=12, y=4)
        self.rppg_status_label = ctk.CTkLabel(
            self.pulse_section_card,
            text="SIMULATED PULSE",
            font=ctk.CTkFont(family="Inter", size=10, weight="bold"),
            text_color="#b45309",
            fg_color="#fef3c7",
            corner_radius=5,
            padx=6,
            pady=1,
        )
        self.rppg_status_label.place(x=176, y=4)

        self.hr_label = ctk.CTkLabel(self.pulse_section_card, text="Heart Rate: -- BPM", font=ctk.CTkFont(family="Inter", size=11), text_color="#334155")
        self.hr_label.place(x=12, y=26)
        self.resp_label = ctk.CTkLabel(self.pulse_section_card, text="Breathing Rate: -- BPM", font=ctk.CTkFont(family="Inter", size=11), text_color="#334155")
        self.resp_label.place(x=12, y=46)
        self.hrv_label = ctk.CTkLabel(self.pulse_section_card, text="HRV (SDNN, short-window): --", font=ctk.CTkFont(family="Inter", size=11), text_color="#334155")
        self.hrv_label.place(x=12, y=66)
        self.baevsky_label = ctk.CTkLabel(self.pulse_section_card, text="Autonomic strain index (experimental): --", font=ctk.CTkFont(family="Inter", size=11), text_color="#64748b")
        self.baevsky_label.place(x=12, y=86)

        # Narrative interpretation text widget
        self.narrative_lbl = ctk.CTkLabel(self.metrics_card, text="Session Details:", font=ctk.CTkFont(family="Inter", size=11, weight="bold"), text_color="#1f2937")
        self.narrative_lbl.place(x=10, y=378)
        
        self.narrative_txt = ctk.CTkTextbox(self.metrics_card, width=324, height=140, wrap="word", font=ctk.CTkFont(family="Inter", size=11), fg_color="#f3f4f6", text_color="#374151", border_width=0, corner_radius=6)
        self.narrative_txt.place(x=8, y=399)
        
        self.report_btn = ctk.CTkButton(self.metrics_card, text="End Session & Generate Report", font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
                                        command=self.end_session, width=324, height=38, fg_color="#1e3a8a", hover_color="#172554")
        self.report_btn.place(x=8, y=545)
        
        # 3. Right Frame (Plot Dashboard containing 3x2 Matplotlib figure canvas)
        self.right_frame = ctk.CTkFrame(self.root, width=464, height=606, fg_color="#ffffff", corner_radius=10, border_width=1, border_color="#d1d5db")
        self.right_frame.place(x=766, y=10)
        
        # Embed Multi-Plot Matplotlib Figure
        self.fig = Figure(figsize=(5.70, 7.42), dpi=80, facecolor="#ffffff")
        gs = self.fig.add_gridspec(3, 2, height_ratios=[0.95, 1.15, 1.15], width_ratios=[1.0, 1.1], hspace=0.56, wspace=0.28)
        self.ax_bvp = self.fig.add_subplot(gs[0, 0])
        self.ax_circumplex = self.fig.add_subplot(gs[0, 1])
        self.ax_affect = self.fig.add_subplot(gs[1, :])
        self.ax_shap = self.fig.add_subplot(gs[2, :])
        self.fig.patch.set_facecolor("#ffffff")
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().place(x=4, y=4, width=456, height=598)
        
        # Generous left/right margins so emotion & SHAP labels never clip
        self.fig.subplots_adjust(left=0.22, right=0.95, top=0.92, bottom=0.06)

        # Permanent Wellness Screening Footer
        self.footer_label = ctk.CTkLabel(
            self.root,
            text="Wellness screening prototype, not a medical device. Consult a doctor for health concerns.",
            font=ctk.CTkFont(family="Inter", size=11),
            text_color="#4b5563",
        )
        self.footer_label.place(x=10, y=620, relwidth=0.98)

    @staticmethod
    def _build_plain_status_line(stress_level, top_emotion, blink_rate, yawn_count, jitter):
        """Returns one concise plain-language summary line for the stress hero card."""
        if stress_level == STRESS_LABELS[2]:
            level_prefix = "High stress:"
        elif stress_level == STRESS_LABELS[1]:
            level_prefix = "Moderate stress:"
        else:
            level_prefix = "Low stress:"

        if top_emotion in ("Happy", "Neutral"):
            expr_part = "relaxed expression"
        elif top_emotion in ("Sad", "Surprise"):
            expr_part = "mixed expression"
        else:
            expr_part = "tense expression"

        if yawn_count >= 2:
            fatigue_part = "frequent yawning"
        elif blink_rate > 28.0:
            fatigue_part = "rapid blinking"
        elif yawn_count == 1:
            fatigue_part = "mild fatigue cues"
        else:
            fatigue_part = "normal blinking"

        if jitter > 2.5:
            return f"{level_prefix} {expr_part}, {fatigue_part}, restless posture"
        return f"{level_prefix} {expr_part}, {fatigue_part}"

    def _draw_circumplex_plot(self, valence, arousal):
        """Plots Russell's 2D Valence-Arousal circumplex with all 7 emotion centers and a moving current-state dot."""
        self.ax_circumplex.clear()
        self.ax_circumplex.set_facecolor("#ffffff")

        theta = np.linspace(0, 2 * np.pi, 100)
        self.ax_circumplex.plot(np.cos(theta), np.sin(theta), color="#e5e7eb", linewidth=1.0)
        self.ax_circumplex.axhline(0.0, color="#d1d5db", linestyle="--", linewidth=0.8)
        self.ax_circumplex.axvline(0.0, color="#d1d5db", linestyle="--", linewidth=0.8)

        label_offsets = {
            'Neutral': (0.06, -0.14),
            'Happy': (-0.12, 0.11),
            'Surprise': (0.06, 0.07),
            'Fear': (0.06, 0.08),
            'Sad': (0.05, -0.15),
            'Angry': (-0.05, -0.16),
            'Disgust': (0.06, -0.10),
        }
        for emo, (vx, ay) in self.emotion.affect_centers.items():
            self.ax_circumplex.scatter(vx, ay, s=16, color="#94a3b8", zorder=2)
            dx, dy = label_offsets.get(emo, (0.05, 0.05))
            self.ax_circumplex.text(vx + dx, ay + dy, emo, fontsize=6.5, color="#475569")

        if len(self.valence_history) > 1:
            self.ax_circumplex.plot(
                self.valence_history[-15:],
                self.arousal_history[-15:],
                color="#0ea5e9",
                linewidth=1.1,
                alpha=0.55,
                zorder=3,
            )

        self.ax_circumplex.scatter(valence, arousal, s=60, color="#ef4444", edgecolors="#111827", linewidths=0.8, zorder=5)

        self.ax_circumplex.set_xlim(-1.05, 1.05)
        self.ax_circumplex.set_ylim(-1.05, 1.05)
        self.ax_circumplex.set_xticks([-1, 0, 1])
        self.ax_circumplex.set_yticks([-1, 0, 1])
        self.ax_circumplex.tick_params(axis='both', labelsize=6.5, colors='#6b7280')
        self.ax_circumplex.set_xlabel("Valence", fontsize=7, color="#4b5563", labelpad=1)
        self.ax_circumplex.set_ylabel("Arousal", fontsize=7, color="#4b5563", labelpad=1)
        self.ax_circumplex.set_title("Russell Valence-Arousal", fontsize=8.5, fontweight='bold', color='#374151', pad=4)

    def _draw_emotion_chart(self, emotion_probs):
        """Plots a dynamic horizontal bar chart of the 7 core emotions based on ONNX CNN predictions."""
        self.ax_affect.clear()
        self.ax_affect.set_facecolor("#ffffff")
        
        labels = self.emotion.classes
        values = [emotion_probs.get(lbl, 0.0) for lbl in labels]
        colors = ['#10b981', '#3b82f6', '#ef4444', '#a855f7', '#f59e0b', '#84cc16', '#6b7280']
        
        bars = self.ax_affect.barh(labels, values, color=colors, height=0.62)
        
        for bar in bars:
            width = bar.get_width()
            self.ax_affect.text(width + 0.02, bar.get_y() + bar.get_height()/2.0, f"{int(width*100)}%",
                                ha='left', va='center', fontsize=7.5, color='#374151', fontweight='bold')
                                 
        self.ax_affect.set_xlim(0, 1.18)
        self.ax_affect.set_title("Facial Emotion Probabilities", fontsize=8.5, fontweight='bold', color='#374151', pad=4)
        self.ax_affect.spines['left'].set_color("#d1d5db")
        self.ax_affect.spines['bottom'].set_color("#d1d5db")
        self.ax_affect.spines['right'].set_visible(False)
        self.ax_affect.spines['top'].set_visible(False)
        self.ax_affect.tick_params(axis='both', colors='#374151', labelsize=7.5)

    def _draw_shap_force_plot(self, shap_data, final_score):
        """Plots non-overlapping per-feature horizontal SHAP contribution bars."""
        self.ax_shap.clear()
        self.ax_shap.set_facecolor("#ffffff")
        
        base_val = shap_data['base_value']
        pos_forces = sorted(shap_data['positive_forces'], key=lambda x: x[1], reverse=True)[:3]
        neg_forces = sorted(shap_data['negative_forces'], key=lambda x: x[1])[:3]
        combined = sorted(pos_forces + neg_forces, key=lambda x: abs(x[1]), reverse=True)[:5]

        if not combined:
            self.ax_shap.text(0.5, 0.5, "Contributions near baseline", ha='center', va='center', fontsize=8, color='#6b7280', transform=self.ax_shap.transAxes)
            self.ax_shap.axis('off')
            return

        short_names = {
            'heart_rate': 'Heart Rate',
            'rmssd': 'HRV RMSSD',
            'sdnn': 'HRV SDNN',
            'blink_rate': 'Blink Rate',
            'yawn_frequency': 'Yawns',
            'pitch': 'Head Pitch',
            'yaw': 'Head Yaw',
            'roll': 'Head Roll',
            'prob_happy': 'Happy',
            'prob_sad': 'Sad',
            'prob_angry': 'Angry',
            'prob_fear': 'Fear',
            'prob_surprise': 'Surprise',
            'prob_disgust': 'Disgust',
            'prob_neutral': 'Neutral',
            'head_jitter': 'Head Jitter',
            'gaze_ratio': 'Gaze Dev',
            'respiratory_rate': 'Resp Rate',
            'baevsky_index': 'Baevsky SI',
        }

        labels = [short_names.get(name, self.explain.label_mapping.get(name, name)) for name, _ in combined]
        vals = [val for _, val in combined]
        bar_colors = ['#ef4444' if v > 0 else '#10b981' for v in vals]
        y_pos = np.arange(len(vals))

        self.ax_shap.barh(y_pos, vals, color=bar_colors, height=0.58)
        self.ax_shap.axvline(0.0, color="#6b7280", linestyle="--", linewidth=0.9)

        max_abs = max(max(abs(v) for v in vals), 1.0)
        pad = max_abs * 0.06
        self.ax_shap.set_xlim(-max_abs * 1.38, max_abs * 1.38)

        for idx, v in enumerate(vals):
            ha = 'left' if v >= 0 else 'right'
            x_txt = v + pad if v >= 0 else v - pad
            txt_col = '#b91c1c' if v > 0 else '#047857'
            self.ax_shap.text(x_txt, idx, f"{v:+.1f}", va='center', ha=ha, fontsize=7, fontweight='bold', color=txt_col)

        self.ax_shap.set_yticks(y_pos)
        self.ax_shap.set_yticklabels(labels, fontsize=7.5, color='#374151')
        self.ax_shap.invert_yaxis()
        self.ax_shap.set_title(f"SHAP Drivers (Base {base_val:.0f} -> Score {final_score:.1f})", fontsize=8.5, fontweight='bold', color='#374151', pad=4)
        self.ax_shap.tick_params(axis='x', colors='#9ca3af', labelsize=7)
        self.ax_shap.spines['top'].set_visible(False)
        self.ax_shap.spines['right'].set_visible(False)
        self.ax_shap.spines['left'].set_color('#d1d5db')
        self.ax_shap.spines['bottom'].set_color('#d1d5db')

    def update_app(self):
        """Webcam loop callback that executes live AI inference and updates the real-time dashboard."""
        frame = None
        
        if self.camera_active and self.cap is not None:
            ret, frame = self.cap.read()
            if not ret:
                frame = None
                
        # Setup dimensions and generate fallback static frame if webcam is blocked or disconnected
        if frame is not None:
            h, w, _ = frame.shape
        else:
            w, h = 640, 480
            frame = np.zeros((h, w, 3), dtype=np.uint8)
            cv2.putText(frame, "Camera Blocked / Disconnected", (100, 220),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, "Please close other apps using the webcam", (70, 260),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 2)
            cv2.ellipse(frame, (w//2, h//2), (100, 140), 0, 0, 360, (0, 0, 255), 2)
            
        annotated_frame = frame.copy()
        
        # Run real-time Face Detection and MediaPipe Landmark Mesh extraction
        bbox, face_crop, raw_landmarks = self.face_detector.detect_face(frame)
        
        # Determine if we should trigger the high-tech simulated backup:
        # If no face is detected for more than 4 seconds (due to privacy block or user stepping away),
        # automatically start the simulated wireframe tracking so the demo works perfectly!
        if raw_landmarks is None:
            if self.no_face_start_time is None:
                self.no_face_start_time = time.time()
            elif time.time() - self.no_face_start_time > 4.0:
                # Generate a high-tech dark wireframe grid scan with a visible digital avatar face
                w, h = 640, 480
                frame = np.zeros((h, w, 3), dtype=np.uint8)
                frame[:] = (35, 30, 30) # Dark background
                
                # 1. Draw Digital Face shape (skin tone)
                cv2.ellipse(frame, (320, 240), (105, 145), 0, 0, 360, (218, 228, 235), -1) # Peach/blue tint skin base
                cv2.ellipse(frame, (320, 240), (105, 145), 0, 0, 360, (80, 120, 180), 2)   # Outline border
                
                # 2. Draw Eyes
                cv2.ellipse(frame, (280, 200), (18, 10), 0, 0, 360, (255, 255, 255), -1)
                cv2.circle(frame, (280, 200), 6, (140, 90, 40), -1) # Colored pupil
                cv2.circle(frame, (280, 200), 3, (0, 0, 0), -1)      # Black iris center
                
                cv2.ellipse(frame, (360, 200), (18, 10), 0, 0, 360, (255, 255, 255), -1)
                cv2.circle(frame, (360, 200), 6, (140, 90, 40), -1)
                cv2.circle(frame, (360, 200), 3, (0, 0, 0), -1)
                
                # 3. Draw Nose
                cv2.line(frame, (320, 200), (320, 245), (100, 140, 200), 3)
                cv2.line(frame, (312, 245), (328, 245), (100, 140, 200), 3)
                
                # 4. Draw Animating Mouth (Smile/Frown transition)
                smile_factor = np.sin(time.time() * 1.5)
                m_cy = int(295 + smile_factor * 12)
                pts = np.array([[275, 290], [320, m_cy], [365, 290]], np.int32)
                cv2.polylines(frame, [pts], False, (60, 60, 150), 3)
                
                # 5. Draw Eyebrows
                cv2.line(frame, (255, 180), (295, 175), (50, 60, 70), 3)
                cv2.line(frame, (345, 175), (385, 180), (50, 60, 70), 3)
                
                # 6. Green scanning line
                scan_y = int(240 + 130 * np.sin(time.time() * 2.5))
                cv2.line(frame, (190, scan_y), (450, scan_y), (0, 255, 0), 1)
                
                cv2.putText(frame, "REAL-TIME FACE TRACKING (SIMULATED BACKUP)", (70, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
                annotated_frame = frame.copy()
                
                bbox = (180, 100, 280, 320)
                raw_landmarks = self.face_detector._fit_geometric_landmarks(180, 100, 280, 320, w, h)
                face_crop = frame[100:420, 180:460]
            else:
                # Still waiting for 4-second timeout. Show real webcam feed
                if frame is not None:
                    cv2.putText(annotated_frame, "SEARCHING FOR FACE (Webcam Stream Active)", (50, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 165, 255), 2)
        else:
            self.no_face_start_time = None
            
        if raw_landmarks is not None:
            # Update camera status label
            self.status_label.configure(text="Camera Active", text_color="#10b981")
            
            # Map normalized coordinates to frame pixel coordinates
            coords = LandmarkExtractor.get_coords(raw_landmarks, w, h)
            
            # 1. Show Face Detection Bounding Box (Green)
            tx, ty, tw, th = bbox
            cv2.rectangle(annotated_frame, (tx, ty), (tx+tw, ty+th), (0, 255, 0), 2)
            cv2.putText(annotated_frame, "Face Target 0", (tx, ty - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # 2. Show 468 Landmark Mesh points (Red dots)
            for lm in raw_landmarks.landmark:
                lx, ly = int(lm.x * w), int(lm.y * h)
                cv2.circle(annotated_frame, (lx, ly), 1, (0, 0, 255), -1)
                
            # 3. Autonomic rPPG extraction (forehead + cheeks ROI -> GREEN channel -> peak-to-peak HR/HRV)
            phys_metrics = self.rppg.update(frame, coords)
            
            # 4. Somatosensory Behavior analysis (EAR blink rate, MAR yawn detection, solvePnP Head Pose)
            behavior_metrics = self.behavior.update_behavior(coords, w, h)
            
            # 5. Deep Emotion Recognition (hold last stable emotion while a yawn is in progress)
            yawn_in_progress = bool(behavior_metrics.get("mouth_open") or behavior_metrics.get("yawning_detected"))
            if yawn_in_progress and self.last_stable_emotion_probs is not None:
                emotion_probs = dict(self.last_stable_emotion_probs)
            elif yawn_in_progress:
                emotion_probs = {c: (1.0 if c == "Neutral" else 0.0) for c in self.emotion.classes}
                emotion_probs["valence"] = 0.0
                emotion_probs["arousal"] = 0.0
            else:
                emotion_probs = self.emotion.predict_emotion(face_crop, coords, {
                    "bpm": phys_metrics['bpm'],
                    "head_jitter": behavior_metrics['head_jitter']
                })
                self.last_stable_emotion_probs = dict(emotion_probs)
            
            valence = emotion_probs.get("valence", 0.0)
            arousal = emotion_probs.get("arousal", 0.0)
            
            # 6. ML Stress Classification Fusion (Physiological + Behavioral + Affective probability fusion)
            prediction = self.stress.predict(phys_metrics, behavior_metrics, emotion_probs)
            
            bpm = phys_metrics['bpm']
            sdnn = phys_metrics['sdnn']
            rmssd = phys_metrics['rmssd']
            rr = phys_metrics['respiratory_rate']
            baevsky_si = phys_metrics['baevsky_index']
            rppg_simulated = phys_metrics.get('is_simulated', True)
            blinks = behavior_metrics.get('total_blinks', behavior_metrics['blink_count'])
            blink_rate = behavior_metrics.get('blink_rate', 0.0)
            yawns = behavior_metrics.get('total_yawns', behavior_metrics['yawn_count'])
            yawn_rate = behavior_metrics.get('yawn_frequency', 0.0)
            jitter = behavior_metrics['head_jitter']
            gaze_ratio = behavior_metrics['gaze_ratio']
            gaze_direction = behavior_metrics['gaze_direction']
            
            raw_stress_score = prediction['stress_score']
            if self.smoothed_stress_score is None:
                self.smoothed_stress_score = raw_stress_score
            else:
                self.smoothed_stress_score = (
                    self.stress_ema_alpha * raw_stress_score
                    + (1.0 - self.stress_ema_alpha) * self.smoothed_stress_score
                )
            stress_score = float(self.smoothed_stress_score)
            stress_level = classify_stress_score(stress_score)
            
            # Record session history (only live and valid HRV/Baevsky values, never simulated warm-up)
            hr_quality = phys_metrics.get('hr_quality', 'noisy')
            self.bpm_history.append(bpm)
            self.resp_history.append(rr)
            self.hr_quality_history.append(hr_quality)
            self.rppg_simulated_history.append(bool(rppg_simulated))
            self.blink_rate_history.append(float(blink_rate))
            self.yawn_rate_history.append(float(yawn_rate))
            if not rppg_simulated:
                self.live_bpm_history.append(bpm)
                self.last_live_hr_quality = hr_quality
                if hr_quality == "good":
                    self.hr_good_bpm_history.append(bpm)
            if not rppg_simulated and baevsky_si is not None and rmssd is not None and sdnn is not None:
                self.si_history.append(baevsky_si)
                self.rmssd_history.append(rmssd)
                self.sdnn_history.append(sdnn)
                self.hrv_valid_timestamps.append(time.time())
            self.stress_score_history.append(stress_score)

            # Log per-frame telemetry (including MAR and guard state) to debug_telemetry.csv
            if behavior_metrics.get("yawn_suppressed"):
                guard_state = "suppressed"
            elif behavior_metrics.get("tracking_suppressed"):
                guard_state = "blink_suppressed"
            else:
                guard_state = "active"
            ibi_str = ";".join(f"{x:.1f}" for x in phys_metrics.get("raw_ibis", []))
            filtered_ibi_str = ";".join(f"{x:.1f}" for x in phys_metrics.get("valid_ibis", []))
            self._debug_csv_writer.writerow([
                f"{time.time():.3f}",
                f"{behavior_metrics['ear']:.4f}",
                f"{behavior_metrics['mar']:.4f}",
                guard_state,
                blinks,
                yawns,
                f"{bpm:.2f}",
                ibi_str,
                filtered_ibi_str,
                f"{sdnn:.2f}" if sdnn is not None else "--",
                f"{rmssd:.2f}" if rmssd is not None else "--",
            ])
            self._debug_csv_file.flush()
            self.valence_history.append(valence)
            self.arousal_history.append(arousal)
            self.blink_count = max(self.blink_count, int(blinks))
            self.yawn_count = max(self.yawn_count, int(yawns))
            self.head_jitters.append(jitter)
            
            if gaze_direction != "Center":
                self.gaze_deviations += 1
                
            top_emotion = max([c for c in emotion_probs.items() if c[0] in self.emotion.classes], key=lambda x: x[1])[0]
            top_emo_prob = emotion_probs.get(top_emotion, 0.0)
            self.dominant_emotions.append(top_emotion)
            
            # 7. SHAP Explainability Engine
            shap_data = self.explain.compute_explanations(prediction, stress_score)
            if isinstance(shap_data, dict) and shap_data.get("contributions"):
                self.shap_contributions_history.append(dict(shap_data["contributions"]))
            
            # Update Pulse status pill & Dashboard UI Cards
            if rppg_simulated:
                self.rppg_status_label.configure(
                    text="SIMULATED PULSE", text_color="#b45309", fg_color="#fef3c7"
                )
            else:
                self.rppg_status_label.configure(
                    text="LIVE rPPG", text_color="#065f46", fg_color="#d1fae5"
                )

            self.hr_label.configure(text=f"Heart Rate: {bpm:.1f} BPM  (quality: {hr_quality})")
            self.hrv_label.configure(
                text=f"HRV (SDNN, short-window): {sdnn:.1f} ms"
                if sdnn is not None
                else "HRV (SDNN, short-window): --"
            )
            self.resp_label.configure(text=f"Breathing Rate: {rr:.1f} BPM")
            self.baevsky_label.configure(
                text=f"Autonomic strain index (experimental): {baevsky_si:.1f}"
                if baevsky_si is not None
                else "Autonomic strain index (experimental): --"
            )
            self.blink_label.configure(text=f"Blinks: {self.blink_count} (rate {blink_rate:.1f}/min)")
            self.yawn_label.configure(text=f"Yawns: {self.yawn_count} (rate {yawn_rate:.1f}/min)")
            self.emotion_label.configure(text=f"Dominant: {top_emotion} ({top_emo_prob*100:.0f}%)")
            self.affect_label.configure(text=f"Valence: {valence:+.2f} | Arousal: {arousal:+.2f}")
            self.score_label.configure(text=f"{stress_score:.1f} / 100")
            
            self.gaze_lbl.configure(text=f"Cognitive Gaze Focus: {gaze_direction}")
            self.gaze_ratio_lbl.configure(text=f"Gaze Ratio: {gaze_ratio:.2f}")
            self.tremor_lbl.configure(text=f"Head Tremor Jitter Index: {jitter:.2f}")
            if behavior_metrics.get('tracking_suppressed'):
                self.guard_label.configure(text="Guard: Suppressed", text_color="#d97706")
            else:
                self.guard_label.configure(text="Guard: Active", text_color="#10b981")
            
            if stress_level == STRESS_LABELS[2]:
                level_text = STRESS_LABELS[2]
                level_color = "#dc2626"
            elif stress_level == STRESS_LABELS[1]:
                level_text = STRESS_LABELS[1]
                level_color = "#d97706"
            else:
                level_text = STRESS_LABELS[0]
                level_color = "#16a34a"
                
            self.level_label.configure(text=level_text, text_color=level_color)
            self.score_label.configure(text_color=level_color)
            self.stress_status_bar.configure(fg_color=level_color)
            self.score_summary_lbl.configure(
                text=self._build_plain_status_line(stress_level, top_emotion, blink_rate, self.yawn_count, jitter)
            )
            
            self.narrative_txt.delete('1.0', tk.END)
            self.narrative_txt.insert(tk.END, shap_data['clinical_narrative'])
            
            # Render live matplotlib graphs on right pane
            self.ax_bvp.clear()
            self.ax_bvp.set_facecolor("#ffffff")
            bvp_color = "#b45309" if rppg_simulated else "#1e3a8a"
            self.ax_bvp.plot(phys_metrics['bvp_wave'][-75:], color=bvp_color, linewidth=1.6)
            self.ax_bvp.axis('off')
            self.ax_bvp.set_title("Estimated pulse wave\n(camera-based, not an ECG)", fontsize=7.2, fontweight='bold', color=bvp_color, pad=4)
                             
            self._draw_circumplex_plot(valence, arousal)
            self._draw_emotion_chart(emotion_probs)
            self._draw_shap_force_plot(shap_data, stress_score)
            
        else:
            # WEBCAM IS ACTIVE/CONNECTED BUT NO FACE DETECTED
            if self.camera_active:
                self.status_label.configure(text="Searching for face...", text_color="#d97706")
            else:
                self.status_label.configure(text="Camera Disconnected", text_color="#ef4444")
                
            self.rppg_status_label.configure(
                text="SIMULATED PULSE", text_color="#b45309", fg_color="#fef3c7"
            )
            self.guard_label.configure(text="Guard: Waiting", text_color="#6b7280")
            self.hr_label.configure(text="Heart Rate: -- BPM")
            self.hrv_label.configure(text="HRV (SDNN, short-window): --")
            self.resp_label.configure(text="Breathing Rate: -- BPM")
            self.baevsky_label.configure(text="Autonomic strain index (experimental): --")
            self.emotion_label.configure(text="Dominant: --")
            self.affect_label.configure(text="Valence: -- | Arousal: --")
            self.score_label.configure(text="-- / 100", text_color="#d97706")
            self.level_label.configure(text="Waiting", text_color="#d97706")
            self.stress_status_bar.configure(fg_color="#d97706")
            self.score_summary_lbl.configure(text="Waiting for face tracking to summarize status")
            
            self.gaze_lbl.configure(text="Cognitive Gaze Focus: --")
            self.gaze_ratio_lbl.configure(text="Gaze Ratio: --")
            self.tremor_lbl.configure(text="Head Tremor Jitter Index: --")
            
            self.narrative_txt.delete('1.0', tk.END)
            self.narrative_txt.insert(tk.END, "SIMULATED PULSE: waiting for face — position your face in front of the camera lens.")
            
            # Reset BVP subplot
            self.ax_bvp.clear()
            self.ax_bvp.set_facecolor("#ffffff")
            self.ax_bvp.plot(np.zeros(75), color="#9ca3af", linewidth=1.5)
            self.ax_bvp.axis('off')
            self.ax_bvp.set_title("Estimated pulse wave\n(camera-based, not an ECG)", fontsize=7.2, fontweight='bold', color='#6b7280', pad=4)

            # Reset Circumplex subplot
            self.ax_circumplex.clear()
            self.ax_circumplex.set_facecolor("#ffffff")
            self.ax_circumplex.text(0.5, 0.5, "No Face\nValence-Arousal", ha='center', va='center',
                                    transform=self.ax_circumplex.transAxes, color='#6b7280', fontsize=8, fontweight='bold')
            self.ax_circumplex.axis('off')
            
            # Reset Emotion probability subplot
            self.ax_affect.clear()
            self.ax_affect.set_facecolor("#ffffff")
            self.ax_affect.text(0.5, 0.5, "No Face Detected\nFor Emotion Chart", horizontalalignment='center',
                               verticalalignment='center', transform=self.ax_affect.transAxes, color='#6b7280',
                               fontsize=9, fontweight='bold')
            self.ax_affect.axis('off')
            
            # Reset SHAP subplot
            self.ax_shap.clear()
            self.ax_shap.set_facecolor("#ffffff")
            self.ax_shap.text(0.5, 0.5, "No Face Detected\nFor Explanation", horizontalalignment='center',
                               verticalalignment='center', transform=self.ax_shap.transAxes, color='#6b7280',
                               fontsize=9, fontweight='bold')
            self.ax_shap.axis('off')
            
        # Draw Matplotlib updates
        self.canvas.draw()
        
        # Render Video Label
        rgb_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
        # Resize to label sizes
        pil_img = Image.fromarray(rgb_frame)
        ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(356, 270))
        
        self.video_label.configure(image=ctk_img, text="")
        self.video_label.image = ctk_img
        
        # Schedule callback in 30ms (approx. 33 FPS)
        self.root.after(30, self.update_app)



    @staticmethod
    def _draw_wrapped_text(c, text, x, y, max_w, font_name="Helvetica", font_size=10, leading=13, text_color=colors.black):
        """Draws word-wrapped text and returns the y coordinate below the last line."""
        c.setFont(font_name, font_size)
        c.setFillColor(text_color)
        words = str(text).split()
        line = ""
        cur_y = y
        for word in words:
            candidate = f"{line} {word}".strip()
            if c.stringWidth(candidate, font_name, font_size) <= max_w:
                line = candidate
            else:
                if line:
                    c.drawString(x, cur_y, line)
                    cur_y -= leading
                line = word
        if line:
            c.drawString(x, cur_y, line)
            cur_y -= leading
        return cur_y

    @staticmethod
    def _plain_shap_label(feature_key, avg_val):
        """Translates internal SHAP feature keys into plain-language driver descriptions."""
        pos = avg_val > 0
        mapping = {
            "prob_happy": ("Less smiling raised the score", "Smiling lowered the score"),
            "prob_sad": ("Downcast expression raised the score", "Steady mood lowered the score"),
            "prob_angry": ("Tense expression raised the score", "Relaxed brow lowered the score"),
            "prob_fear": ("Worried expression raised the score", "Calm expression lowered the score"),
            "prob_surprise": ("Startled expression raised the score", "Even expression lowered the score"),
            "prob_disgust": ("Discomfort expression raised the score", "Comfortable expression lowered the score"),
            "prob_neutral": ("Neutral expression slightly raised it", "Calm expression lowered the score"),
            "heart_rate": ("Higher estimated pulse raised the score", "Steady estimated pulse lowered the score"),
            "blink_rate": ("Frequent blinking raised the score", "Comfortable blinking lowered the score"),
            "yawn_frequency": ("Frequent yawning raised the score", "No frequent yawning lowered the score"),
            "head_jitter": ("Head fidgeting raised the score", "Still posture lowered the score"),
            "gaze_ratio": ("Frequent looking away raised the score", "Steady gaze lowered the score"),
            "respiratory_rate": ("Faster breathing raised the score", "Steady breathing lowered the score"),
            "rmssd": ("Uneven pulse rhythm raised the score", "Steady pulse rhythm lowered the score"),
            "sdnn": ("Variable pulse timing raised the score", "Consistent pulse timing lowered the score"),
            "baevsky_index": ("Higher pulse strain raised the score", "Relaxed pulse pace lowered the score"),
        }
        up_lbl, down_lbl = mapping.get(
            feature_key,
            (f"{feature_key} raised the score", f"{feature_key} lowered the score"),
        )
        return up_lbl if pos else down_lbl

    def _evaluate_session_hrv(self):
        """Returns session HRV/Baevsky summary only if >=30s of clean, stable live values exist."""
        ts = sorted(self.hrv_valid_timestamps)
        live_seconds = sum(min(b - a, 2.0) for a, b in zip(ts, ts[1:])) if len(ts) >= 2 else 0.0

        has_samples = len(self.rmssd_history) >= 10 and len(self.si_history) >= 10
        if not (live_seconds >= 30.0 and has_samples):
            return {"valid": False, "live_seconds": live_seconds, "avg_rmssd": None, "avg_sdnn": None, "avg_si": None}

        rmssd_arr = np.asarray(self.rmssd_history, dtype=float)
        si_arr = np.asarray(self.si_history, dtype=float)
        avg_rmssd = float(np.mean(rmssd_arr))
        std_rmssd = float(np.std(rmssd_arr))
        avg_si = float(np.mean(si_arr))

        avg_sdnn = float(np.mean(self.sdnn_history)) if self.sdnn_history else None
        std_sdnn = float(np.std(self.sdnn_history)) if self.sdnn_history else 0.0

        rmssd_in_range = 10.0 <= avg_rmssd <= 100.0
        rmssd_stable = avg_rmssd > 0.0 and std_rmssd < 0.40 * avg_rmssd
        sdnn_stable = (avg_sdnn is None) or (avg_sdnn > 0.0 and std_sdnn < 0.40 * avg_sdnn)

        valid = bool(rmssd_in_range and rmssd_stable and sdnn_stable)
        return {
            "valid": valid,
            "live_seconds": live_seconds,
            "avg_rmssd": avg_rmssd if valid else None,
            "avg_sdnn": avg_sdnn if valid else None,
            "avg_si": avg_si if valid else None,
            "std_rmssd": std_rmssd,
        }

    def end_session(self):
        """Generates a layperson-friendly multi-page PDF report plus a technical appendix page."""
        from collections import Counter

        pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Clinical_Stress_Report.pdf")
        base_dir = os.path.dirname(os.path.abspath(__file__))

        # --- 1. Aggregate Session Statistics & Gating ---
        duration_sec = max(0, int(round(time.time() - self.start_time)))
        total_frames = len(self.stress_score_history)
        live_frames = sum(1 for sim in self.rppg_simulated_history if not sim)
        good_live_frames = sum(
            1 for sim, q in zip(self.rppg_simulated_history, self.hr_quality_history)
            if (not sim) and q == "good"
        )
        pulse_wave_good = bool(
            good_live_frames >= 5
            and (
                self.last_live_hr_quality == "good"
                or (live_frames > 0 and (good_live_frames / live_frames) >= 0.5)
            )
        )

        avg_bpm = (
            float(np.mean(self.hr_good_bpm_history))
            if self.hr_good_bpm_history
            else (float(np.mean(self.live_bpm_history)) if self.live_bpm_history else (float(np.mean(self.bpm_history)) if self.bpm_history else 72.0))
        )
        avg_resp = float(np.mean(self.resp_history)) if self.resp_history else 16.0
        hrv_summary = self._evaluate_session_hrv()
        hrv_report_valid = hrv_summary["valid"]
        avg_si = hrv_summary["avg_si"]
        avg_rmssd = hrv_summary["avg_rmssd"]
        avg_sdnn = hrv_summary["avg_sdnn"]

        avg_stress = float(np.mean(self.stress_score_history)) if self.stress_score_history else 35.0
        avg_valence = float(np.mean(self.valence_history)) if self.valence_history else 0.0
        avg_arousal = float(np.mean(self.arousal_history)) if self.arousal_history else 0.0
        avg_jitter = float(np.mean(self.head_jitters)) if self.head_jitters else 0.5
        avg_blink_rate = float(np.mean(self.blink_rate_history)) if self.blink_rate_history else (
            (self.blink_count * 60.0 / max(1, duration_sec)) if duration_sec > 0 else 0.0
        )
        avg_yawn_rate = float(np.mean(self.yawn_rate_history)) if self.yawn_rate_history else 0.0

        emotion_counter = Counter(self.dominant_emotions)
        dominant_emotion = emotion_counter.most_common(1)[0][0] if self.dominant_emotions else "Neutral"

        # Plain-language overall stress level
        if avg_stress <= STRESS_LOW_MAX:
            overall_word = "low"
            overall_label = "Low Stress"
        elif avg_stress <= STRESS_MODERATE_MAX:
            overall_word = "moderate"
            overall_label = "Moderate"
        else:
            overall_word = "high"
            overall_label = "High Stress"

        # Signal quality (Good / Fair / Poor)
        if total_frames < 10 or duration_sec < 10 or live_frames == 0 or good_live_frames == 0:
            signal_quality_label = "Poor" if (total_frames < 10 or duration_sec < 10 or live_frames == 0) else "Fair"
            if good_live_frames == 0 and live_frames > 0 and duration_sec >= 10:
                signal_quality_note = "Facial tracking worked well, but the camera pulse signal was noisy."
            else:
                signal_quality_note = "This check-in was too short or shaky to collect a reliable pulse reading."
        elif pulse_wave_good and duration_sec >= 15 and (good_live_frames / max(1, live_frames)) >= 0.4:
            signal_quality_label = "Good"
            signal_quality_note = "Your face and estimated camera pulse were tracked clearly for most of this session."
        else:
            signal_quality_label = "Fair"
            signal_quality_note = "Facial tracking was steady, though parts of the camera pulse signal had noise."

        insufficient_summary = (duration_sec < 15) or (signal_quality_label == "Poor")
        summary_headline = (
            "Not enough data for a reliable summary"
            if insufficient_summary
            else f"Your stress indicators were {overall_word} during this session"
        )

        # Technical Appendix autonomic assessment (using strict gating)
        if not hrv_report_valid:
            autonomic_status = "Indeterminate"
        elif avg_si > 300:
            autonomic_status = "Hyper-sympathicotonia (Severe Strain)"
        elif avg_si > 150:
            autonomic_status = "Sympathicotonia (Moderate Load)"
        elif avg_rmssd >= 30.0:
            autonomic_status = "Normotonia (Healthy Homeostasis)"
        elif avg_rmssd >= 25.0:
            autonomic_status = "Normotonia (Borderline HRV)"
        else:
            autonomic_status = "Low Vagal Tone (Reduced HRV)"

        # --- 2. Build Traffic-Light Cards (Page 1, zero jargon) ---
        palette = {
            "green": ("#15803d", "#dcfce7", "#86efac"),
            "amber": ("#b45309", "#fef3c7", "#fcd34d"),
            "red": ("#b91c1c", "#fee2e2", "#fca5a5"),
        }

        brief_session = (total_frames < 5) or (duration_sec < 5)

        # Card 1: Facial Expression
        if brief_session or not self.dominant_emotions:
            expr_card = ("Facial Expression", "amber", "Unavailable", "Not measured reliably in this session.")
        elif dominant_emotion in ("Happy", "Neutral"):
            expr_msg = (
                "You showed relaxed, positive facial expressions for most of the session."
                if dominant_emotion == "Happy"
                else "Your facial expression stayed mostly calm and neutral."
            )
            expr_card = ("Facial Expression", "green", "Relaxed", expr_msg)
        elif dominant_emotion in ("Sad", "Surprise"):
            expr_card = ("Facial Expression", "amber", "Mixed", "Your face showed brief signs of tiredness or tension at times.")
        else:
            expr_card = ("Facial Expression", "red", "Tense", "Your facial expressions frequently looked tense or frustrated.")

        # Card 2: Fatigue (blinks and yawns)
        if brief_session:
            fatigue_card = ("Fatigue (Blinks & Yawns)", "amber", "Unavailable", "Not measured reliably in this session.")
        elif self.yawn_count >= 2 or avg_blink_rate > 28.0:
            fatigue_card = ("Fatigue (Blinks & Yawns)", "red", "Tired", "Frequent yawning or rapid blinking suggested tiredness or eye strain.")
        elif self.yawn_count == 1 or avg_blink_rate > 22.0 or avg_blink_rate < 6.0:
            fatigue_card = ("Fatigue (Blinks & Yawns)", "amber", "Mild", "A yawn or unusual blink pace hinted at mild screen fatigue.")
        else:
            fatigue_card = ("Fatigue (Blinks & Yawns)", "green", "Rested", "Your blinking was steady and you did not show signs of yawning fatigue.")

        # Card 3: Pulse
        if brief_session or good_live_frames < 5 or not self.hr_good_bpm_history:
            pulse_card = ("Pulse", "amber", "Unavailable", "Not measured reliably in this session.")
        elif avg_bpm < 60.0:
            pulse_card = ("Pulse", "amber", "Lower Side", f"Estimated camera pulse was on the lower side around {avg_bpm:.0f} beats per minute.")
        elif avg_bpm <= 90.0:
            pulse_card = ("Pulse", "green", "Typical Range", f"Estimated camera pulse stayed in the typical resting range around {avg_bpm:.0f} beats per minute.")
        elif avg_bpm <= 100.0:
            pulse_card = ("Pulse", "amber", "Slightly Elevated", f"Estimated camera pulse averaged {avg_bpm:.0f} beats per minute.")
        else:
            pulse_card = ("Pulse", "red", "Elevated", f"Estimated camera pulse was elevated around {avg_bpm:.0f} beats per minute.")

        # Card 4: Overall
        if brief_session or insufficient_summary:
            overall_badge = "Too Short" if duration_sec < 15 else "Low Signal"
            overall_card = ("Overall", "amber", overall_badge, "Not measured reliably in this session.")
        elif avg_stress <= STRESS_LOW_MAX:
            overall_card = ("Overall", "green", "Low", f"Your overall stress indicators stayed low ({avg_stress:.0f} out of 100).")
        elif avg_stress <= STRESS_MODERATE_MAX:
            overall_card = ("Overall", "amber", "Moderate", f"Your overall stress indicators were moderate ({avg_stress:.0f} out of 100).")
        else:
            overall_card = ("Overall", "red", "High", f"Your overall stress indicators were high ({avg_stress:.0f} out of 100).")

        cards = [expr_card, fatigue_card, pulse_card, overall_card]

        # --- 3. Average SHAP Contributions for "What influenced your score" ---
        avg_shap = {}
        if self.shap_contributions_history:
            all_keys = set()
            for entry in self.shap_contributions_history:
                all_keys.update(entry.keys())
            for k in all_keys:
                vals = [entry[k] for entry in self.shap_contributions_history if k in entry]
                if vals:
                    mean_v = float(np.mean(vals))
                    if abs(mean_v) >= 0.05:
                        avg_shap[k] = mean_v

        # --- 4. Render Matplotlib Charts ---
        temp_timeline_path = os.path.join(base_dir, "temp_pdf_timeline.png")
        temp_shap_path = os.path.join(base_dir, "temp_pdf_shap.png")
        temp_pulse_path = os.path.join(base_dir, "temp_pdf_pulse.png")

        # Chart A: Stress Score Timeline with Low/Moderate/High shaded bands
        fig_tl, ax_tl = plt.subplots(figsize=(7.2, 2.2), dpi=140, facecolor="#ffffff")
        ax_tl.axhspan(0, STRESS_LOW_MAX, color="#dcfce7", alpha=0.85, label=f"Low (0-{int(STRESS_LOW_MAX)})")
        ax_tl.axhspan(STRESS_LOW_MAX, STRESS_MODERATE_MAX, color="#fef3c7", alpha=0.85, label=f"Moderate ({int(STRESS_LOW_MAX)}-{int(STRESS_MODERATE_MAX)})")
        ax_tl.axhspan(STRESS_MODERATE_MAX, 100, color="#fee2e2", alpha=0.85, label=f"High ({int(STRESS_MODERATE_MAX)}-100)")
        ax_tl.axhline(STRESS_LOW_MAX, color="#16a34a", linestyle="--", linewidth=0.8, alpha=0.7)
        ax_tl.axhline(STRESS_MODERATE_MAX, color="#dc2626", linestyle="--", linewidth=0.8, alpha=0.7)
        if self.stress_score_history:
            x_vals = list(range(1, len(self.stress_score_history) + 1))
            if len(x_vals) == 1:
                ax_tl.plot(x_vals, self.stress_score_history, marker="o", color="#1e3a8a", linewidth=2.0)
                ax_tl.set_xlim(0.5, 1.5)
            else:
                ax_tl.plot(x_vals, self.stress_score_history, color="#1e3a8a", linewidth=2.0, label="Your Score")
                ax_tl.set_xlim(1, len(x_vals))
        ax_tl.set_ylim(0, 100)
        ax_tl.set_title("Stress Score Timeline", fontsize=10, fontweight="bold", color="#0f172a")
        ax_tl.set_xlabel("Session Progress (Readings)", fontsize=8, color="#334155")
        ax_tl.set_ylabel("Score (0-100)", fontsize=8, color="#334155")
        ax_tl.tick_params(labelsize=8)
        ax_tl.spines["top"].set_visible(False)
        ax_tl.spines["right"].set_visible(False)
        ax_tl.legend(loc="upper right", fontsize=7, ncol=4, framealpha=0.9)
        plt.tight_layout()
        fig_tl.savefig(temp_timeline_path, dpi=140)
        plt.close(fig_tl)

        # Chart B: "What influenced your score" plain SHAP horizontal bar chart (hide rmssd/sdnn when HRV gating fails)
        chart_shap = {
            k: v for k, v in avg_shap.items()
            if hrv_report_valid or k not in ("rmssd", "sdnn")
        }
        fig_sh, ax_sh = plt.subplots(figsize=(7.2, 2.35), dpi=140, facecolor="#ffffff")
        if chart_shap:
            top_items = sorted(chart_shap.items(), key=lambda kv: abs(kv[1]), reverse=True)[:5]
            top_items.reverse()  # largest driver at top
            labels = [self._plain_shap_label(k, v) for k, v in top_items]
            vals = [v for _, v in top_items]
            bar_colors = ["#ef4444" if v > 0 else "#16a34a" for v in vals]
            y_pos = np.arange(len(labels))
            ax_sh.barh(y_pos, vals, color=bar_colors, height=0.58)
            ax_sh.set_yticks(y_pos)
            ax_sh.set_yticklabels(labels, fontsize=8.5, color="#1e293b")
            ax_sh.axvline(0.0, color="#64748b", linewidth=1.0, linestyle="--")
            max_abs = max(max(abs(v) for v in vals) * 1.25, 5.0)
            ax_sh.set_xlim(-max_abs, max_abs)
            for yi, v in enumerate(vals):
                offset = 0.35 if v >= 0 else -0.35
                ha = "left" if v >= 0 else "right"
                ax_sh.text(v + offset, yi, f"{v:+.1f}", va="center", ha=ha, fontsize=7.5, fontweight="bold", color="#334155")
            ax_sh.set_xlabel("Lowered score  <--  Impact on score  -->  Raised score", fontsize=8, color="#475569")
        else:
            ax_sh.axis("off")
            ax_sh.text(0.5, 0.5, "Not enough data to summarize individual score drivers.", ha="center", va="center", fontsize=10, color="#64748b")
        ax_sh.set_title("What influenced your score", fontsize=10, fontweight="bold", color="#0f172a")
        ax_sh.spines["top"].set_visible(False)
        ax_sh.spines["right"].set_visible(False)
        plt.tight_layout()
        fig_sh.savefig(temp_shap_path, dpi=140)
        plt.close(fig_sh)

        # Chart C: Pulse wave plot ONLY when heart rate quality is "good"
        if pulse_wave_good and len(self.rppg.bvp_signal) > 2:
            fig_pw, ax_pw = plt.subplots(figsize=(7.2, 2.0), dpi=140, facecolor="#ffffff")
            ax_pw.plot(self.rppg.bvp_signal, color="#1d4ed8", linewidth=1.5)
            ax_pw.set_title("Estimated pulse wave (camera-based, not an ECG)", fontsize=10, fontweight="bold", color="#0f172a")
            ax_pw.set_xlabel("Recent samples", fontsize=8, color="#475569")
            ax_pw.set_ylabel("Relative wave", fontsize=8, color="#475569")
            ax_pw.tick_params(labelsize=8)
            ax_pw.grid(True, linestyle=":", alpha=0.45)
            ax_pw.spines["top"].set_visible(False)
            ax_pw.spines["right"].set_visible(False)
            plt.tight_layout()
            fig_pw.savefig(temp_pulse_path, dpi=140)
            plt.close(fig_pw)

        # --- 5. Assemble Multi-Page ReportLab PDF ---
        c = canvas.Canvas(pdf_path, pagesize=letter)
        w_pdf, h_pdf = letter

        # ======================== PAGE 1 ========================
        # Header Banner
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.rect(0, h_pdf - 76, w_pdf, 76, fill=True, stroke=False)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 17)
        c.drawString(40, h_pdf - 38, "Personal Wellness Check-In Summary")
        c.setFont("Helvetica", 9.5)
        c.setFillColor(colors.HexColor("#dbeafe"))
        c.drawString(40, h_pdf - 56, "Camera-based summary of facial expressions, fatigue cues, and estimated pulse")
        c.drawRightString(w_pdf - 40, h_pdf - 38, time.strftime("%Y-%m-%d %H:%M"))
        c.drawRightString(w_pdf - 40, h_pdf - 54, f"Session length: {duration_sec} sec")

        # Plain-Language Summary Card (Page 1 Top)
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.setLineWidth(1)
        c.roundRect(40, h_pdf - 190, w_pdf - 80, 102, 6, fill=True, stroke=True)

        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 14)
        c.drawString(54, h_pdf - 114, summary_headline)

        self._draw_wrapped_text(
            c,
            "What this is based on: your facial expressions, blinking, yawning, head movement, and an estimated pulse measured from the camera.",
            x=54,
            y=h_pdf - 134,
            max_w=w_pdf - 108,
            font_name="Helvetica",
            font_size=9.5,
            leading=13,
            text_color=colors.HexColor("#334155"),
        )

        # Signal quality badge (Good / Fair / Poor)
        sq_key = {"Good": "green", "Fair": "amber", "Poor": "red"}[signal_quality_label]
        sq_fg, sq_bg, sq_bd = palette[sq_key]
        c.setFillColor(colors.HexColor(sq_bg))
        c.setStrokeColor(colors.HexColor(sq_bd))
        c.roundRect(54, h_pdf - 180, 136, 21, 4, fill=True, stroke=True)
        c.setFillColor(colors.HexColor(sq_fg))
        c.setFont("Helvetica-Bold", 9.5)
        c.drawCentredString(54 + 68, h_pdf - 173, f"Signal quality: {signal_quality_label}")

        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica", 9.0)
        c.drawString(200, h_pdf - 173, signal_quality_note[:82])

        # Boxed Disclaimer on Page 1
        c.setFillColor(colors.HexColor("#fffbeb"))
        c.setStrokeColor(colors.HexColor("#d97706"))
        c.setLineWidth(1.2)
        c.roundRect(40, h_pdf - 280, w_pdf - 80, 78, 6, fill=True, stroke=True)
        c.setFillColor(colors.HexColor("#b45309"))
        c.setFont("Helvetica-Bold", 9)
        c.drawString(54, h_pdf - 218, "IMPORTANT WELLNESS SCREENING NOTICE")
        disclaimer_text = (
            "This is a wellness screening prototype, not a medical device. It cannot diagnose stress, "
            "anxiety or any heart condition. Camera-based heart rate is approximate. If you feel unwell, "
            "have chest pain or palpitations, or feel ongoing stress, please consult a doctor."
        )
        self._draw_wrapped_text(
            c,
            disclaimer_text,
            x=54,
            y=h_pdf - 234,
            max_w=w_pdf - 108,
            font_name="Helvetica",
            font_size=9.2,
            leading=12.5,
            text_color=colors.HexColor("#451a03"),
        )

        # Four Traffic-Light Cards (2x2 Grid, plain language only)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 11.5)
        c.drawString(40, h_pdf - 302, "Session Breakdown at a Glance")

        card_w = 256
        card_h = 92
        positions = [
            (40, h_pdf - 404),
            (316, h_pdf - 404),
            (40, h_pdf - 508),
            (316, h_pdf - 508),
        ]
        for (title, tone, badge, sentence), (cx, cy) in zip(cards, positions):
            fg_hex, bg_hex, bd_hex = palette[tone]
            c.setFillColor(colors.HexColor("#ffffff"))
            c.setStrokeColor(colors.HexColor(bd_hex))
            c.setLineWidth(1.0)
            c.roundRect(cx, cy, card_w, card_h, 6, fill=True, stroke=True)

            # Left traffic-light accent bar
            c.setFillColor(colors.HexColor(fg_hex))
            c.rect(cx, cy, 6, card_h, fill=True, stroke=False)

            # Traffic dot + card title
            c.circle(cx + 18, cy + card_h - 19, 5, fill=True, stroke=False)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 10.5)
            c.drawString(cx + 28, cy + card_h - 23, title)

            # Status pill top-right
            pill_w = max(56, c.stringWidth(badge, "Helvetica-Bold", 8) + 14)
            c.setFillColor(colors.HexColor(bg_hex))
            c.roundRect(cx + card_w - pill_w - 8, cy + card_h - 27, pill_w, 16, 4, fill=True, stroke=False)
            c.setFillColor(colors.HexColor(fg_hex))
            c.setFont("Helvetica-Bold", 8)
            c.drawCentredString(cx + card_w - pill_w / 2.0 - 8, cy + card_h - 22, badge)

            # One plain sentence
            self._draw_wrapped_text(
                c,
                sentence,
                x=cx + 14,
                y=cy + card_h - 44,
                max_w=card_w - 24,
                font_name="Helvetica",
                font_size=9.3,
                leading=12.5,
                text_color=colors.HexColor("#334155"),
            )

        # Page 1 Chart: Stress Score Timeline + one-line caption
        c.drawImage(temp_timeline_path, 40, h_pdf - 712, width=w_pdf - 80, height=188)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Oblique", 8.8)
        c.drawString(42, h_pdf - 725, "Timeline caption: Green marks low stress (0-40), yellow marks moderate (40-65), and red marks high (65-100).")

        # Page 1 Footer
        c.setFont("Helvetica-Oblique", 8.5)
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawString(40, 32, "Wellness screening prototype — not a medical diagnosis.")
        c.drawRightString(w_pdf - 40, 32, "Page 1 of 3")
        c.showPage()

        # ======================== PAGE 2 ========================
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.rect(0, h_pdf - 54, w_pdf, 54, fill=True, stroke=False)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(40, h_pdf - 33, "What Influenced Your Score, Pulse & Next Steps")

        # SHAP plain-language chart
        c.drawImage(temp_shap_path, 40, h_pdf - 258, width=w_pdf - 80, height=192)

        # Pulse wave chart (gated strictly on "good" heart rate quality)
        if pulse_wave_good and os.path.exists(temp_pulse_path):
            c.drawImage(temp_pulse_path, 40, h_pdf - 446, width=w_pdf - 80, height=172)
        else:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.setStrokeColor(colors.HexColor("#cbd5e1"))
            c.setLineWidth(1)
            c.roundRect(40, h_pdf - 420, w_pdf - 80, 140, 6, fill=True, stroke=True)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 10.5)
            c.drawCentredString(w_pdf / 2.0, h_pdf - 315, "Estimated pulse wave (camera-based, not an ECG)")
            c.setFillColor(colors.HexColor("#b45309"))
            c.setFont("Helvetica-Bold", 11)
            c.drawCentredString(w_pdf / 2.0, h_pdf - 355, "Pulse signal too noisy to display")

        # Suggested Next Steps Section
        ns_top = h_pdf - 468
        c.setFillColor(colors.HexColor("#f0fdf4"))
        c.setStrokeColor(colors.HexColor("#86efac"))
        c.setLineWidth(1)
        c.roundRect(40, ns_top - 118, w_pdf - 80, 118, 6, fill=True, stroke=True)
        c.setFillColor(colors.HexColor("#14532d"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(54, ns_top - 20, "Suggested next steps")
        next_steps = [
            "- Take a short 5-minute break away from screens and stretch your shoulders.",
            "- Rest your eyes by looking at something across the room for 20 seconds.",
            "- Drink a glass of water and take a few slow, relaxed breaths.",
            "- If high scores keep happening, or if you ever feel unwell, talk to a doctor or counselor.",
        ]
        ny = ns_top - 38
        for step_line in next_steps:
            ny = self._draw_wrapped_text(
                c, step_line, x=54, y=ny, max_w=w_pdf - 108,
                font_name="Helvetica", font_size=9.5, leading=13, text_color=colors.HexColor("#1e293b")
            ) - 2

        # Session Quality Section (explicitly listing what could not be measured)
        sq_top = ns_top - 134
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.setLineWidth(1)
        c.roundRect(40, sq_top - 136, w_pdf - 80, 136, 6, fill=True, stroke=True)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(54, sq_top - 20, "Session quality")

        unmeasured_items = []
        if brief_session:
            unmeasured_items.append("- Facial expressions, blinking, and yawning: Session was too brief to measure reliably.")
        if live_frames == 0:
            unmeasured_items.append("- Estimated camera pulse: Not enough continuous face tracking time to extract a live pulse.")
        elif not pulse_wave_good:
            unmeasured_items.append("- Camera pulse waveform: Pulse signal was too noisy to display reliably (try steady front lighting).")
        if not hrv_report_valid:
            unmeasured_items.append("- Longer-window pulse rhythm variability: Could not be assessed (needs at least 30 seconds of clean, steady pulse).")
        if not unmeasured_items:
            unmeasured_items.append("- Expressions, blinking, yawning, and estimated camera pulse all had good tracking quality in this session.")
            unmeasured_items.append("- Note: Camera-based estimates are for general wellness awareness only, not clinical testing.")

        qy = self._draw_wrapped_text(
            c, f"Overall capture quality: {signal_quality_label}. What could not be measured reliably:",
            x=54, y=sq_top - 38, max_w=w_pdf - 108,
            font_name="Helvetica-Bold", font_size=9.5, leading=13, text_color=colors.HexColor("#334155")
        ) - 3
        for item_line in unmeasured_items:
            qy = self._draw_wrapped_text(
                c, item_line, x=54, y=qy, max_w=w_pdf - 108,
                font_name="Helvetica", font_size=9.2, leading=12.5, text_color=colors.HexColor("#334155")
            ) - 2

        c.setFont("Helvetica-Oblique", 8.5)
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawString(40, 32, "Technical measurements for reviewers are provided on the next page.")
        c.drawRightString(w_pdf - 40, 32, "Page 2 of 3")
        c.showPage()

        # ======================== PAGE 3: TECHNICAL APPENDIX ========================
        c.setFillColor(colors.HexColor("#334155"))
        c.rect(0, h_pdf - 64, w_pdf, 64, fill=True, stroke=False)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(40, h_pdf - 32, "Technical Appendix — Exact Reviewer Metrics")
        c.setFont("Helvetica", 9.5)
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.drawString(40, h_pdf - 50, "Quantitative telemetry, gating outcomes, and model features (not intended for patient self-interpretation)")

        # Section 1: Session & Signal Gating
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, h_pdf - 92, "1. Session Metadata & Gating Checks")
        c.setFont("Helvetica", 9.5)
        c.drawString(45, h_pdf - 110, f"Subject ID: {self.employee_id}   |   Date: {time.strftime('%Y-%m-%d %H:%M:%S')}   |   Duration: {duration_sec} s")
        c.drawString(45, h_pdf - 126, f"Frames Logged: {total_frames} total   |   Live rPPG: {live_frames} frames   |   Good-Quality Pulse: {good_live_frames} frames")
        live_sec_disp = hrv_summary.get("live_seconds", 0.0)
        hrv_gate_str = (
            f"PASSED ({live_sec_disp:.1f}s clean live data, RMSSD CV ok)"
            if hrv_report_valid
            else f"FAILED ({live_sec_disp:.1f}s clean live data; requires >=30s, mean RMSSD 10-100ms, std <40% mean)"
        )
        c.drawString(45, h_pdf - 142, f"HRV / Baevsky Gating: {hrv_gate_str}")

        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.line(40, h_pdf - 154, w_pdf - 40, h_pdf - 154)

        # Section 2: Physiological & Autonomic Exact Numbers
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, h_pdf - 176, "2. Physiological & Autonomic Numbers (Gated)")
        c.setFont("Helvetica", 9.5)
        hr_note = f"{avg_bpm:.1f} BPM (last live quality: {self.last_live_hr_quality or 'none'})" if live_frames > 0 else f"{avg_bpm:.1f} BPM (no live rPPG frames; fallback/warm-up only)"
        c.drawString(45, h_pdf - 194, f"Average Heart Rate: {hr_note}")
        c.drawString(45, h_pdf - 210, f"Average Respiration Rate (experimental): {avg_resp:.1f} Breaths/min")
        if hrv_report_valid:
            c.drawString(45, h_pdf - 226, f"HRV RMSSD (experimental, short-window): {avg_rmssd:.2f} ms (std: {hrv_summary.get('std_rmssd', 0.0):.2f} ms)")
            sdnn_disp = f"{avg_sdnn:.2f} ms" if avg_sdnn is not None else "unavailable"
            c.drawString(45, h_pdf - 242, f"HRV SDNN (experimental, short-window): {sdnn_disp}")
            c.drawString(45, h_pdf - 258, f"Baevsky Stress Index: {avg_si:.1f}")
            c.drawString(45, h_pdf - 274, f"Autonomic Tone (experimental): {autonomic_status}")
        else:
            c.drawString(45, h_pdf - 226, "HRV (RMSSD/SDNN, experimental, short-window): HRV unavailable (insufficient clean signal)")
            c.drawString(45, h_pdf - 242, "Baevsky Stress Index: unavailable")
            c.drawString(45, h_pdf - 258, "Autonomic Tone (experimental): Indeterminate")
            c.drawString(45, h_pdf - 274, "HRV Assessment Note: HRV could not be assessed from this session's data.")

        c.line(40, h_pdf - 288, w_pdf - 40, h_pdf - 288)

        # Section 3: Behavioral, Affective & Fused Stress Numbers
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, h_pdf - 310, "3. Behavioral, Affective & Stress Classifier Metrics")
        c.setFont("Helvetica", 9.5)
        c.drawString(45, h_pdf - 328, f"Mean Fused Stress Score: {avg_stress:.2f} / 100  (Class: {overall_label}; Low <= {STRESS_LOW_MAX:.0f}, Mod <= {STRESS_MODERATE_MAX:.0f})")
        c.drawString(45, h_pdf - 344, f"Total Eye Blinks: {self.blink_count}  (mean rate: {avg_blink_rate:.1f} /min)   |   Total Yawning Events: {self.yawn_count}  (mean rate: {avg_yawn_rate:.1f} /min)")
        c.drawString(45, h_pdf - 360, f"Gaze Deviations / Saccades: {self.gaze_deviations}   |   Mean Head Tremor Jitter Index: {avg_jitter:.3f}")
        c.drawString(45, h_pdf - 376, f"Dominant Facial Expression: {dominant_emotion}   |   Mean Valence: {avg_valence:+.3f}   |   Mean Arousal: {avg_arousal:+.3f}")

        c.line(40, h_pdf - 390, w_pdf - 40, h_pdf - 390)

        # Section 4: SHAP Feature Contributions Table
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, h_pdf - 412, "4. Mean SHAP Feature Contributions (Score Points vs Training Mean)")
        c.setFont("Helvetica", 9.2)
        sy = h_pdf - 430
        if avg_shap:
            for fk, fv in sorted(avg_shap.items(), key=lambda kv: abs(kv[1]), reverse=True)[:10]:
                if (not hrv_report_valid) and fk in ("rmssd", "sdnn"):
                    c.drawString(48, sy, f"{fk:<20}  {fv:+7.2f} pts")
                else:
                    c.drawString(48, sy, f"{fk:<20}  {fv:+7.2f} pts    ({self._plain_shap_label(fk, fv)})")
                sy -= 15
        else:
            c.drawString(48, sy, "No SHAP feature contributions logged in this session.")

        c.setFont("Helvetica-Oblique", 8.5)
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawString(40, 32, "Technical Appendix — Experimental wellness screening prototype.")
        c.drawRightString(w_pdf - 40, 32, "Page 3 of 3")
        c.showPage()
        c.save()

        # Remove temporary image files
        for p in (temp_timeline_path, temp_shap_path, temp_pulse_path):
            try:
                if os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass

        # Open PDF automatically
        try:
            os.startfile(pdf_path)
            print(f"Clinical Report PDF saved and opened: {pdf_path}")
        except Exception as e:
            print(f"Report saved at {pdf_path}. Open failed: {e}")

    def __del__(self):
        if getattr(self, "_debug_csv_file", None) is not None and not self._debug_csv_file.closed:
            try:
                self._debug_csv_file.close()
            except Exception:
                pass
        if getattr(self, "cap", None) is not None:
            self.cap.release()

if __name__ == "__main__":
    # Start native Tkinter application
    root = ctk.CTk()
    app = StressMonitorApp(root)
    root.mainloop()
