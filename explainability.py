import numpy as np

class ExplainabilityEngine:
    """
    Explainable AI Engine.
    Computes SHAP-like feature contributions relative to a training baseline.
    Generates:
    - Custom SHAP Force Plot coordinates (visualizing feature forces pushing the score).
    - Multi-system Clinical Narrative interpretations detailing specific physiological,
      behavioral, and affective stress pathways.
    """
    def __init__(self):
        # Human-readable feature labels
        self.label_mapping = {
            'heart_rate': 'Heart Rate (BPM)',
            'hrv_sdnn': 'HRV (SDNN)',
            'rmssd': 'HRV (RMSSD)',
            'sdnn': 'HRV (SDNN)',
            'blink_rate': 'Blink Rate (/min)',
            'yawn_frequency': 'Yawning Frequency',
            'pitch': 'Head Pose Pitch',
            'yaw': 'Head Pose Yaw',
            'roll': 'Head Pose Roll',
            'prob_happy': 'Happy Expression',
            'prob_sad': 'Sad Expression',
            'prob_angry': 'Angry Expression',
            'prob_fear': 'Fear Expression',
            'prob_surprise': 'Surprise Expression',
            'prob_disgust': 'Disgust Expression',
            'prob_neutral': 'Neutral Expression',
            'head_jitter': 'Head Tremor Index',
            'gaze_ratio': 'Gaze Deviation',
            'respiratory_rate': 'Breathing Rate',
            'baevsky_index': 'Baevsky Stress Index'
        }
        
        # Approximate standard deviations to normalize differences
        self.feature_scales = {
            'heart_rate': 10.0,
            'hrv_sdnn': 12.0,
            'rmssd': 10.0,
            'sdnn': 12.0,
            'blink_rate': 6.0,
            'yawn_frequency': 4.0,
            'pitch': 8.0,
            'yaw': 8.0,
            'roll': 6.0,
            'prob_happy': 0.15,
            'prob_sad': 0.15,
            'prob_angry': 0.15,
            'prob_fear': 0.15,
            'prob_surprise': 0.15,
            'prob_disgust': 0.15,
            'prob_neutral': 0.25,
            'head_jitter': 1.0,
            'gaze_ratio': 0.15,
            'respiratory_rate': 4.0,
            'baevsky_index': 60.0
        }
        
        # Directional weights (+1 increases stress score, -1 decreases stress score)
        self.feature_weights = {
            'heart_rate': 1.2,
            'hrv_sdnn': -1.2,
            'rmssd': -1.2,
            'sdnn': -1.2,
            'blink_rate': 0.6,
            'yawn_frequency': 0.5,
            'pitch': 0.1,
            'yaw': 0.1,
            'roll': 0.1,
            'prob_happy': -1.0,
            'prob_sad': 0.8,
            'prob_angry': 1.2,
            'prob_fear': 1.4,
            'prob_surprise': 0.3,
            'prob_disgust': 0.8,
            'prob_neutral': -0.5,
            'head_jitter': 0.8,
            'gaze_ratio': 0.6,
            'respiratory_rate': 0.7,
            'baevsky_index': 1.6
        }

    def compute_explanations(self, prediction_result, stress_score):
        """
        Computes SHAP-like contributions for the current prediction.
        
        Args:
            prediction_result (dict): Output from StressPredictor.predict.
            stress_score (float): Calculated 0-100 stress score.
            
        Returns:
            dict: Structured explainability metrics including force plot data and clinical narratives.
        """
        current_features = prediction_result['feature_vector']
        baseline_means = prediction_result['baseline_mean']
        
        contributions = {}
        
        # Base value: center point of the stress score scale (e.g. 35.0)
        base_value = 35.0
        
        for name in current_features:
            val = current_features[name]
            base = baseline_means.get(name, val)
            std = self.feature_scales.get(name, 1.0)
            weight = self.feature_weights.get(name, 0.0)
            
            if name in ['pitch', 'yaw', 'roll']:
                diff = (abs(val) - abs(base)) / std
            elif name == 'gaze_ratio':
                # Gaze ratio deviation from center (0.5)
                diff = (abs(val - 0.5) - 0.08) / std
            else:
                diff = (val - base) / std
                
            contrib = diff * weight
            contributions[name] = float(contrib)
            
        # Scale contributions so their sum matches the difference between stress_score and base_value
        total_contrib = sum(contributions.values())
        diff_score = stress_score - base_value
        
        if total_contrib != 0:
            scale_factor = diff_score / total_contrib
            for name in contributions:
                contributions[name] *= scale_factor
                
        # Sort contributions to find top positive and negative drivers
        sorted_contribs = sorted(contributions.items(), key=lambda x: x[1], reverse=True)
        
        # 1. SHAP FORCE PLOT SEGMENTS
        # Separate positive (pushing up) and negative (pulling down) forces
        pos_forces = []
        neg_forces = []
        
        for name, val in sorted_contribs:
            if val > 0:
                pos_forces.append((name, val))
            elif val < 0:
                neg_forces.append((name, val))
                
        # 2. GENERATE CLINICAL NARRATIVES
        narrative = self._generate_clinical_narrative(current_features, contributions)
        
        # Formatting list reasons for the UI display
        reasons = []
        for name, score in sorted_contribs:
            val = current_features[name]
            label = self.label_mapping.get(name, name)
            if score > 1.5:
                if name == 'heart_rate':
                    reasons.append(f"+ High Heart Rate ({val:.1f} BPM)")
                elif name == 'baevsky_index':
                    reasons.append(f"+ High Autonomic Strain (Baevsky SI: {val:.1f})")
                elif name in ['rmssd', 'sdnn', 'hrv_sdnn']:
                    reasons.append(f"+ Reduced HRV / Vagal tone ({val:.1f} ms)")
                elif name == 'head_jitter':
                    reasons.append(f"+ Head Micro-Tremors / Jitter")
                elif name == 'gaze_ratio':
                    reasons.append(f"+ Eye Gaze Deviation (Distraction)")
            elif score < -1.5:
                if name == 'heart_rate':
                    reasons.append(f"- Calm Heart Rate ({val:.1f} BPM)")
                elif name in ['rmssd', 'sdnn', 'hrv_sdnn']:
                    reasons.append(f"- Strong Vagal / Parasympathetic HRV")
                elif name == 'prob_happy' and val > 0.3:
                    reasons.append(f"- Positive Valence ({val*100:.0f}%)")
                    
        if not reasons:
            reasons = ["* Autonomic and behavioral metrics are within normal baseline thresholds."]
            
        return {
            "contributions": contributions,
            "sorted_contributions": sorted_contribs,
            "base_value": base_value,
            "positive_forces": pos_forces,
            "negative_forces": neg_forces,
            "reasons": reasons,
            "clinical_narrative": narrative
        }

    def _generate_clinical_narrative(self, features, contributions):
        """Generates a structured, medically modeled clinical narrative paragraph explaining stress pathways."""
        paragraphs = []
        
        # 1. Autonomic/Physiological Pathway
        hr = features.get('heart_rate', 72.0)
        si = features.get('baevsky_index', 85.0)
        rmssd = features.get('rmssd', 38.0)
        
        if si > 150 or hr > 85 or rmssd < 25:
            phys_text = "AUTONOMIC STRAIN DETECTED: "
            reasons_phys = []
            if si > 150:
                reasons_phys.append(f"a highly elevated Baevsky Stress Index ({si:.1f}) indicating sympathetic hyper-activation")
            if hr > 85:
                reasons_phys.append(f"cardiac acceleration ({hr:.1f} BPM)")
            if rmssd < 25:
                reasons_phys.append(f"reduced vagal/parasympathetic regulation (HRV: {rmssd:.1f} ms)")
            phys_text += "The subject displays " + ", ".join(reasons_phys) + ". This reflects significant autonomic strain."
            paragraphs.append(phys_text)
        else:
            paragraphs.append("AUTONOMIC HOMEOSTASIS: The subject exhibits healthy autonomic tone with stable cardiac rhythm (HRV: %.1f ms) and normal Baevsky stress index (%.1f)." % (rmssd, si))
            
        # 2. Somatomotor/Fatigue Pathway
        jitter = features.get('head_jitter', 0.0)
        blinks = features.get('blink_rate', 14.0)
        yawns = features.get('yawn_frequency', 0.0)
        
        soma_reasons = []
        if jitter > 1.8:
            soma_reasons.append(f"high-frequency micro-tremors in head pose (Tremor Index: {jitter:.2f}) signifying physical tension or somatic fatigue")
        if blinks > 24.0:
            soma_reasons.append(f"eye blink rate acceleration ({blinks:.1f}/min) indicating visual strain or cognitive overload")
        if yawns > 0:
            soma_reasons.append("frequent yawning reflecting oxygen debt or physical exhaustion")
            
        if soma_reasons:
            paragraphs.append("SOMATOMOTOR LOAD: Behavioral indicators show " + " and ".join(soma_reasons) + ".")
        else:
            paragraphs.append("BEHAVIORAL FOCUS: Visual attention patterns and head micro-movements are stable, indicating normal physical focus.")
            
        # 3. Affective/Emotional Pathway
        happy = features.get('prob_happy', 0.0)
        fear = features.get('prob_fear', 0.0)
        angry = features.get('prob_angry', 0.0)
        sad = features.get('prob_sad', 0.0)
        
        neg_val = fear + angry + sad
        if neg_val > 0.35:
            affect_text = "AFFECTIVE STRAIN: Facial micro-expressions show "
            if fear > 0.2:
                affect_text += f"high fear-state markers ({fear*100:.0f}%), "
            if angry > 0.2:
                affect_text += f"frowning/brow tension ({angry*100:.0f}%), "
            if sad > 0.2:
                affect_text += f"sadness expressions ({sad*100:.0f}%), "
            affect_text += "indicating emotional stress mapping to the high-activation unpleasant quadrant of Russell's circumplex."
            paragraphs.append(affect_text)
        elif happy > 0.4:
            paragraphs.append("AFFECTIVE HOME: Facial expressions indicate a pleasant, low-stress emotional state (Valence positive, Happy: %.0f%%)." % (happy*100))
        else:
            paragraphs.append("AFFECTIVE NEUTRALITY: Facial muscle micro-tension is minimal, reflecting an emotionally neutral baseline.")
            
        return "\n\n".join(paragraphs)
