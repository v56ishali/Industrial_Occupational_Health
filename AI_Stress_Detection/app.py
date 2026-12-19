import streamlit as st
import cv2
import numpy as np
import time
import matplotlib.pyplot as plt
import os

# Set page layout to wide and dark theme configurations
st.set_page_config(
    page_title="AI Occupational Stress Monitor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom dark theme and professional font aesthetics using custom CSS
st.markdown("""
    <style>
        .reportview-container {
            background: #0f1116;
        }
        .main {
            background: #0f1116;
            color: #e2e8f0;
        }
        h1, h2, h3 {
            color: #f8fafc !important;
            font-family: 'Outfit', 'Inter', sans-serif;
        }
        .metric-card {
            background-color: #1e293b;
            border: 1px solid #334155;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
            text-align: center;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #38bdf8;
        }
        .metric-label {
            font-size: 12px;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .stress-high {
            background-color: #991b1b;
            border: 1px solid #f87171;
            color: white;
            padding: 10px;
            border-radius: 8px;
            font-weight: bold;
            text-align: center;
            font-size: 22px;
        }
        .stress-medium {
            background-color: #854d0e;
            border: 1px solid #facc15;
            color: white;
            padding: 10px;
            border-radius: 8px;
            font-weight: bold;
            text-align: center;
            font-size: 22px;
        }
        .stress-low {
            background-color: #065f46;
            border: 1px solid #34d399;
            color: white;
            padding: 10px;
            border-radius: 8px;
            font-weight: bold;
            text-align: center;
            font-size: 22px;
        }
    </style>
""", unsafe_allow_html=True)

# Import AI Modules
from modules.face_detection import FaceDetector
from modules.face_tracking import CentroidTracker
from modules.landmarks import LandmarkExtractor
from modules.behavior import BehaviorAnalyzer
from modules.rppg import RPPGAnalyzer
from modules.emotion import EmotionRecognizer
from modules.stress_prediction import StressPredictor
from modules.explainability import ExplainabilityEngine
from modules.constants import STRESS_LABELS, classify_stress_score, score_to_class_index

# Initialize session state for AI instances to prevent reload costs
if 'face_detector' not in st.session_state:
    st.session_state.face_detector = FaceDetector()
    st.session_state.tracker = CentroidTracker()
    st.session_state.behavior = BehaviorAnalyzer()
    st.session_state.rppg = RPPGAnalyzer()
    st.session_state.emotion = EmotionRecognizer()
    st.session_state.stress = StressPredictor()
    st.session_state.explain = ExplainabilityEngine()

# Initialize drawing utils for landmarks overlay, handling import stubs for environments lacking legacy solutions
try:
    import mediapipe as mp
    if not hasattr(mp, 'solutions') or not hasattr(mp.solutions, 'drawing_utils'):
        raise AttributeError("mediapipe.solutions.drawing_utils is not available")
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles
    mp_face_mesh = mp.solutions.face_mesh
    HAS_MP_DRAWING = True
except (ImportError, AttributeError):
    HAS_MP_DRAWING = False

# Page title header
st.title("🛡️ AI-Driven Occupational Stress Detection System")
st.markdown("### Industrial Occupational Health Real-time Monitor")
st.markdown("---")

# Sidebar configurations
st.sidebar.image("https://img.icons8.com/isometric/100/null/brain.png", width=70)
st.sidebar.markdown("## Configuration Panel")

employee_id = st.sidebar.text_input("Employee ID", value="Employee_001")
monitor_active = st.sidebar.toggle("Start Stress Monitor", value=False)

st.sidebar.markdown("---")
st.sidebar.markdown("### System Configuration")
use_webcam = st.sidebar.checkbox("Use Live Webcam", value=True)
sim_stress_trigger = st.sidebar.slider("Simulate Cognitive Load (Stress multiplier)", 1.0, 2.0, 1.0, step=0.1)

st.sidebar.markdown("### Technical Status")
backend_desc = "OpenCV Cascade + Custom Mesh" if st.session_state.face_detector.use_fallback else "MediaPipe Face Mesh"
st.sidebar.info(f"Detection: {backend_desc}\nModel: XGBoost / Random Forest Multimodal Fusion\nrPPG ROI: Cheeks + Forehead Green Channel\nLandmarks: MediaPipe 468 mesh")

# Create layout layout
col1, col2 = st.columns([5, 4])

with col1:
    st.markdown("#### 📹 Live Camera Feed")
    camera_placeholder = st.empty()
    st.markdown("📈 **Blood Volume Pulse (BVP) Waveform**")
    bvp_placeholder = st.empty()

with col2:
    st.markdown("#### 📊 Real-Time Metrics Dashboard")
    
    # Grid of physiological & behavioral metrics
    metric_cols = st.columns(2)
    with metric_cols[0]:
        hr_placeholder = st.empty()
        blink_placeholder = st.empty()
    with metric_cols[1]:
        hrv_placeholder = st.empty()
        yawn_placeholder = st.empty()
        
    st.markdown("#### 🎭 Emotion Probabilities")
    emotion_placeholder = st.empty()
    
    st.markdown("#### 🎯 Occupational Stress Level")
    stress_placeholder = st.empty()
    
    st.markdown("#### 🔍 Explainable AI (XAI) - Feature Contributions")
    xai_placeholder = st.empty()
    reasons_placeholder = st.empty()

# Mock frame generation if camera fails or is disabled
def make_mock_frame(width=640, height=480):
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    cv2.putText(frame, "Webcam Off / Simulation Mode Active", (50, 240),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    # draw a generic outline of a face for visualization
    cv2.ellipse(frame, (width//2, height//2), (100, 140), 0, 0, 360, (100, 255, 100), 2)
    cv2.circle(frame, (width//2 - 35, height//2 - 40), 10, (100, 255, 100), -1)
    cv2.circle(frame, (width//2 + 35, height//2 - 40), 10, (100, 255, 100), -1)
    cv2.ellipse(frame, (width//2, height//2 + 50), (40, 15), 0, 0, 180, (100, 255, 100), 2)
    return frame

# Main Loop execution
if monitor_active:
    cap = None
    if use_webcam:
        # Use primary webcam
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            st.warning("Could not open live webcam. Running in simulation mode.")
            cap = None
            
    try:
        while monitor_active:
            frame = None
            if cap is not None:
                ret, frame = cap.read()
                if not ret:
                    frame = None
            
            # Setup dimensions
            if frame is not None:
                h, w, _ = frame.shape
            else:
                w, h = 640, 480
                frame = make_mock_frame(w, h)
                
            # Copy to annotate
            annotated_frame = frame.copy()
            
            # Execute face detection
            bbox, face_crop, raw_landmarks = st.session_state.face_detector.detect_face(frame)
            
            # Extract landmarks and analyze
            if raw_landmarks is not None:
                # Get scaled landmarks coordinates
                coords = LandmarkExtractor.get_coords(raw_landmarks, w, h)
                
                # Draw landmarks on the annotated frame
                if HAS_MP_DRAWING and not st.session_state.face_detector.use_fallback:
                    try:
                        mp_drawing.draw_landmarks(
                            image=annotated_frame,
                            landmark_list=raw_landmarks,
                            connections=mp_face_mesh.FACEMESH_TESSELATION,
                            landmark_drawing_spec=None,
                            connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_tesselation_style()
                        )
                    except Exception:
                        # Fallback to simple green circle dots if draw fails
                        for lm in raw_landmarks.landmark:
                            cv2.circle(annotated_frame, (int(lm.x * w), int(lm.y * h)), 2, (16, 185, 129), -1)
                else:
                    # Manual draw loop (glowing emerald dots)
                    for lm in raw_landmarks.landmark:
                        # Check if coordinates are initialized to non-neutral indices
                        if lm.x != 0.5 or lm.y != 0.5:
                            cv2.circle(annotated_frame, (int(lm.x * w), int(lm.y * h)), 3, (16, 185, 129), -1)
                
                # Update metrics
                behavior_metrics = st.session_state.behavior.update_behavior(coords, w, h)
                phys_metrics = st.session_state.rppg.update(frame, coords)
                emotion_probs = st.session_state.emotion.predict_emotion(face_crop, coords)
                
                # Track face bounding box
                tracked_faces = st.session_state.tracker.update([bbox])
                for track_id, rect in tracked_faces.items():
                    tx, ty, tw, th = rect
                    cv2.rectangle(annotated_frame, (tx, ty), (tx+tw, ty+th), (56, 189, 248), 2)
                    cv2.putText(annotated_frame, f"ID: {employee_id}", (tx, ty - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (56, 189, 248), 2)
            else:
                # Running simulated inputs
                # Generate realistic random variations
                sim_ear = 0.28 + np.random.normal(0, 0.02)
                sim_mar = 0.20 + np.random.normal(0, 0.05)
                
                behavior_metrics = {
                    "ear": sim_ear,
                    "blink_rate": 14.0 + np.random.normal(0, 1.0) * sim_stress_trigger,
                    "blink_count": 5,
                    "mar": sim_mar,
                    "yawning_detected": False,
                    "yawn_frequency": 0.0,
                    "yawn_count": 0,
                    "pitch": np.random.normal(0, 3.0),
                    "yaw": np.random.normal(0, 3.0),
                    "roll": np.random.normal(0, 2.0)
                }
                
                # Trigger slightly elevated heart rate and lower HRV based on slider trigger
                base_hr = (72.0 + (sim_stress_trigger - 1.0) * 20.0)
                st.session_state.rppg.bpm = 0.95 * st.session_state.rppg.bpm + 0.05 * base_hr
                
                phys_metrics = st.session_state.rppg.update(None, None)
                emotion_probs = st.session_state.emotion.predict_emotion(None, None)
                
                # Shift emotion probabilities if simulated cognitive load slider is high
                if sim_stress_trigger > 1.4:
                    # increase fear/angry probability
                    probs = np.array([0.05, 0.15, 0.15, 0.25, 0.05, 0.05, 0.30])
                    probs = probs / np.sum(probs)
                    emotion_probs = dict(zip(st.session_state.emotion.classes, probs))
            
            # Predict stress level (Multimodal Fusion)
            prediction = st.session_state.stress.predict(phys_metrics, behavior_metrics, emotion_probs)
            
            # Adjust predicted stress output with the simulation slider if in fallback/simulation mode
            if raw_landmarks is None and sim_stress_trigger > 1.3:
                # Derive consistent score and label from the same shared thresholds
                forced_score = float(np.clip(30.0 + (sim_stress_trigger - 1.0) * 65.0, 0.0, 100.0))
                prediction['stress_score'] = forced_score
                prediction['stress_level'] = classify_stress_score(forced_score)
                prediction['class_index'] = score_to_class_index(forced_score)
                prediction['confidence'] = 0.75 + (sim_stress_trigger * 0.05)
                
            # Explain predictions (Explainable AI - XAI)
            stress_score = prediction['stress_score']
            explanation = st.session_state.explain.compute_explanations(prediction, stress_score)
            
            # Render camera image placeholder
            rgb_annotated = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
            camera_placeholder.image(rgb_annotated, channels="RGB", use_container_width=True)
            
            # Render BVP wave graph
            bvp_wave = phys_metrics['bvp_wave']
            bvp_placeholder.line_chart(bvp_wave, height=130)
            
            # Update metrics placeholders with custom card CSS structure
            hr_quality = phys_metrics.get('hr_quality', 'noisy')
            hr_placeholder.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{phys_metrics['bpm']:.1f} BPM <span style='font-size:13px; color:#94a3b8;'>({hr_quality})</span></div>
                    <div class="metric-label">Heart Rate</div>
                </div>
            """, unsafe_allow_html=True)
            
            rmssd_display = f"{phys_metrics['rmssd']:.1f} ms" if phys_metrics.get('rmssd') is not None else "-- ms"
            hrv_placeholder.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{rmssd_display}</div>
                    <div class="metric-label">HRV (RMSSD, experimental, short-window)</div>
                </div>
            """, unsafe_allow_html=True)
            
            blink_placeholder.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{behavior_metrics['blink_rate']:.1f} /min</div>
                    <div class="metric-label">Blink Rate</div>
                </div>
            """, unsafe_allow_html=True)
            
            yawn_status = "Detected" if behavior_metrics['yawning_detected'] else "Not Detected"
            yawn_placeholder.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{yawn_status}</div>
                    <div class="metric-label">Yawning</div>
                </div>
            """, unsafe_allow_html=True)
            
            # Render Emotion probability distributions in real time (exclude valence/arousal keys)
            emotion_html = ""
            filtered_emotions = {
                k: v for k, v in emotion_probs.items() if k in st.session_state.emotion.classes
            }
            for emotion, prob in sorted(filtered_emotions.items(), key=lambda x: x[1], reverse=True)[:3]:
                percentage = int(prob * 100)
                emotion_html += f"""
                    <div style='margin-bottom: 5px;'>
                        <span style='display:inline-block; width:80px;'>{emotion}</span>
                        <div style='display:inline-block; width:150px; background-color:#334155; border-radius:5px;'>
                            <div style='width:{percentage}%; background-color:#38bdf8; height:10px; border-radius:5px;'></div>
                        </div>
                        <span style='margin-left: 10px; font-weight:bold;'>{percentage}%</span>
                    </div>
                """
            emotion_placeholder.html(emotion_html)
            
            # Render Stress Result Prediction Card
            stress_level = prediction['stress_level']
            confidence = prediction['confidence'] * 100
            
            if stress_level == STRESS_LABELS[2]:
                stress_css_class = "stress-high"
            elif stress_level == STRESS_LABELS[1]:
                stress_css_class = "stress-medium"
            else:
                stress_css_class = "stress-low"
                
            stress_placeholder.markdown(f"""
                <div class="{stress_css_class}">
                    {stress_level.upper()} ({stress_score:.1f}/100) <span style='font-size:14px; font-weight:normal; opacity:0.8;'><br/>Confidence: {confidence:.1f}%</span>
                </div>
            """, unsafe_allow_html=True)
            
            # Render Explainable AI Horizontal Bar Chart
            fig, ax = plt.subplots(figsize=(6, 2.5), facecolor='#0f1116')
            ax.set_facecolor('#0f1116')
            
            # Filter top 6 features for presentation clarity
            contribs = explanation['sorted_contributions']
            top_contribs = contribs[:3] + contribs[-3:] # top 3 positive, bottom 3 negative
            # Remove duplicate names in list slice
            top_contribs = list(dict(top_contribs).items())
            
            labels = [st.session_state.explain.label_mapping.get(x[0], x[0]) for x in top_contribs]
            scores = [x[1] for x in top_contribs]
            
            colors = ['#ef4444' if x > 0 else '#10b981' for x in scores]
            y_pos = np.arange(len(labels))
            
            ax.barh(y_pos, scores, align='center', color=colors, height=0.6)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(labels, color='#e2e8f0', fontsize=8)
            ax.invert_yaxis()  # top features at the top
            
            # Style grid and spines
            ax.spines['left'].set_color('#334155')
            ax.spines['bottom'].set_color('#334155')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.tick_params(axis='x', colors='#e2e8f0', labelsize=8)
            ax.axvline(0, color='#334155', linewidth=0.8, linestyle='--')
            
            plt.tight_layout()
            xai_placeholder.pyplot(fig)
            plt.close(fig)
            
            # Render feature contribution bullet points
            reasons_html = "<div style='background-color:#1e293b; padding: 10px; border-radius:5px; border:1px solid #334155;'>"
            reasons_html += "<strong style='font-size:13px; color:#94a3b8;'>Key Drivers:</strong><br/>"
            for r in explanation['reasons']:
                color = "#f87171" if r.startswith("+") else ("#34d399" if r.startswith("-") else "#94a3b8")
                reasons_html += f"<span style='color:{color}; font-size:13px; font-family:monospace;'>{r}</span><br/>"
            reasons_html += "</div>"
            reasons_placeholder.html(reasons_html)
            
            # Rest to match target FPS
            time.sleep(0.04)
            
    except Exception as err:
        st.error(f"Execution Error: {err}")
    finally:
        if cap is not None:
            cap.release()
else:
    # Display inactive page canvas
    camera_placeholder.image(make_mock_frame(), use_container_width=True)
    bvp_placeholder.info("BVP waveform starts drawing once monitor is activated.")
    
    hr_placeholder.markdown("""
        <div class="metric-card">
            <div class="metric-value">-- BPM</div>
            <div class="metric-label">Heart Rate</div>
        </div>
    """, unsafe_allow_html=True)
    
    hrv_placeholder.markdown("""
        <div class="metric-card">
            <div class="metric-value">-- ms</div>
            <div class="metric-label">HRV (RMSSD)</div>
        </div>
    """, unsafe_allow_html=True)
    
    blink_placeholder.markdown("""
        <div class="metric-card">
            <div class="metric-value">-- /min</div>
            <div class="metric-label">Blink Rate</div>
        </div>
    """, unsafe_allow_html=True)
    
    yawn_placeholder.markdown("""
        <div class="metric-card">
            <div class="metric-value">--</div>
            <div class="metric-label">Yawning</div>
        </div>
    """, unsafe_allow_html=True)
    
    emotion_placeholder.info("Activate stress monitor to load emotion distributions.")
    stress_placeholder.markdown("""
        <div style="background-color: #1e293b; border: 1px solid #334155; color: #94a3b8; padding: 10px; border-radius: 8px; font-weight: bold; text-align: center; font-size: 22px;">
            MONITOR INACTIVE
        </div>
    """, unsafe_allow_html=True)
    xai_placeholder.info("Explainable AI metrics populate during real-time tracking.")
