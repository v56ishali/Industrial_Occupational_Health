import numpy as np

try:
    from AI_Stress_Detection.modules.constants import DEFAULT_LIVE_BASELINES, HEAD_JITTER_TREMOR_THRESHOLD
except ImportError:
    from modules.constants import DEFAULT_LIVE_BASELINES, HEAD_JITTER_TREMOR_THRESHOLD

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
            'rmssd': 'HRV (RMSSD, exp.)',
            'sdnn': 'HRV (SDNN, exp.)',
            'blink_rate': 'Blink Rate (/min)',
            'yawn_frequency': 'Yawning Frequency',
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
            'rmssd': 10.0,
            'sdnn': 12.0,
            'blink_rate': 6.0,
            'yawn_frequency': 4.0,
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
            'rmssd': -1.2,
            'sdnn': -1.2,
            'blink_rate': 0.6,
            'yawn_frequency': 0.5,
            'prob_happy': -1.4,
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
        current_features = dict(prediction_result['feature_vector'])
        live_context = prediction_result.get('live_context', {})
        hrv_available = bool(live_context.get('hrv_available', True))
        baevsky_val = live_context.get('baevsky_index')
        if not hrv_available or baevsky_val is None:
            current_features.pop('sdnn', None)
            current_features.pop('rmssd', None)
            current_features.pop('baevsky_index', None)
        for key in ('respiratory_rate', 'head_jitter', 'gaze_ratio'):
            if live_context.get(key) is not None:
                current_features[key] = live_context[key]
        if hrv_available and baevsky_val is not None:
            current_features['baevsky_index'] = baevsky_val

        baseline_means = dict(DEFAULT_LIVE_BASELINES)
        baseline_means.update(prediction_result['baseline_mean'])
        
        contributions = {}
        
        # Base value: center point of the stress score scale (e.g. 35.0)
        base_value = 35.0
        
        for name in current_features:
            val = current_features[name]
            if val is None:
                continue
            base = baseline_means.get(name, val)
            std = self.feature_scales.get(name, 1.0)
            weight = self.feature_weights.get(name, 0.0)
            
            if name == 'gaze_ratio':
                # Gaze ratio deviation from center (0.5)
                diff = (abs(val - 0.5) - 0.08) / std
            else:
                diff = (val - base) / std
                
            contrib = diff * weight
            contributions[name] = float(contrib)
            
        # Scale positive and negative buckets independently with strictly non-negative multipliers
        # so signs never invert (e.g., positive Happy expression never becomes a positive stress driver).
        pos_sum = sum(v for v in contributions.values() if v > 0)
        neg_sum = sum(v for v in contributions.values() if v < 0)
        diff_score = stress_score - base_value
        
        if pos_sum > 0 and neg_sum < 0:
            if diff_score >= 0:
                neg_scale = 0.5
                pos_scale = max(0.0, (diff_score - neg_scale * neg_sum) / pos_sum)
            else:
                pos_scale = 0.5
                neg_scale = max(0.0, (diff_score - pos_scale * pos_sum) / neg_sum)
            for name, v in contributions.items():
                contributions[name] = v * (pos_scale if v >= 0 else neg_scale)
        elif pos_sum > 0 and diff_score > 0:
            scale = diff_score / pos_sum
            for name in contributions:
                contributions[name] *= scale
        elif neg_sum < 0 and diff_score < 0:
            scale = diff_score / neg_sum
            for name in contributions:
                contributions[name] *= scale
                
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
        narrative = self._generate_clinical_narrative(current_features, contributions, live_context)
        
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
                elif name in ['rmssd', 'sdnn']:
                    reasons.append(f"+ Reduced HRV / Vagal tone ({val:.1f} ms)")
                elif name == 'head_jitter':
                    reasons.append(f"+ Head Micro-Tremors / Jitter ({val:.2f})")
                elif name == 'gaze_ratio':
                    reasons.append(f"+ Eye Gaze Deviation ({val:.2f})")
                elif name == 'prob_angry':
                    reasons.append(f"+ Anger / Brow Tension ({val*100:.0f}%)")
                elif name == 'prob_fear':
                    reasons.append(f"+ Fear / Threat Vigilance ({val*100:.0f}%)")
                elif name == 'prob_sad':
                    reasons.append(f"+ Sadness / Low Affect ({val*100:.0f}%)")
                elif name == 'prob_surprise':
                    reasons.append(f"+ Startle / Surprise ({val*100:.0f}%)")
                elif name == 'prob_disgust':
                    reasons.append(f"+ Disgust / Aversion ({val*100:.0f}%)")
            elif score < -1.5:
                if name == 'heart_rate':
                    reasons.append(f"- Calm Heart Rate ({val:.1f} BPM)")
                elif name in ['rmssd', 'sdnn']:
                    reasons.append(f"- Strong Vagal / Parasympathetic HRV ({val:.1f} ms)")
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

    def _generate_clinical_narrative(self, features, contributions, live_context=None):
        """Generates a structured clinical narrative reflecting live physiological, behavioral, and affective values."""
        live_context = live_context or {}
        paragraphs = []
        
        # 1. Autonomic/Physiological Pathway
        hr = features.get('heart_rate', 72.0)
        si = live_context.get('baevsky_index')
        rmssd = live_context.get('rmssd_live', features.get('rmssd'))
        sdnn = live_context.get('sdnn_live', features.get('sdnn'))
        rppg_simulated = bool(live_context.get('rppg_simulated', False))
        rppg_status = live_context.get('rppg_status', 'LIVE rPPG')
        
        if rppg_simulated:
            paragraphs.append(
                f"{rppg_status}: Placeholder cardiac signal active (simulated HR: {hr:.1f} BPM, "
                f"RMSSD: {rmssd:.1f} ms, SDNN: {sdnn:.1f} ms, Baevsky SI: {si:.1f}); "
                f"not measured from live skin rPPG yet."
            )
        elif si is None or rmssd is None or sdnn is None:
            paragraphs.append(
                f"{rppg_status}: Measured heart rate is {hr:.1f} BPM; HRV unavailable "
                f"(short window — awaiting >= 6 outlier-filtered IBIs for experimental HRV and Baevsky SI)."
            )
        elif si > 150 or hr > 85 or rmssd < 25:
            phys_text = f"AUTONOMIC STRAIN DETECTED ({rppg_status}): "
            reasons_phys = []
            if si > 150:
                reasons_phys.append(f"elevated Baevsky Stress Index ({si:.1f}) indicating sympathetic activation")
            if hr > 85:
                reasons_phys.append(f"cardiac acceleration (HR: {hr:.1f} BPM)")
            if rmssd < 25:
                reasons_phys.append(f"reduced experimental short-window HRV (RMSSD: {rmssd:.1f} ms, SDNN: {sdnn:.1f} ms)")
            if not reasons_phys:
                reasons_phys.append(f"HR {hr:.1f} BPM, RMSSD {rmssd:.1f} ms, Baevsky SI {si:.1f}")
            phys_text += f"Measured telemetry shows {', '.join(reasons_phys)}."
            paragraphs.append(phys_text)
        else:
            paragraphs.append(
                f"AUTONOMIC HOMEOSTASIS ({rppg_status}): Measured cardiac rhythm is {hr:.1f} BPM "
                f"with experimental short-window HRV (RMSSD: {rmssd:.1f} ms, SDNN: {sdnn:.1f} ms) and Baevsky Stress Index {si:.1f}."
            )
            
        # 2. Somatomotor/Fatigue Pathway
        jitter = features.get('head_jitter', live_context.get('head_jitter', 0.0))
        blinks = features.get('blink_rate', 14.0)
        yawns = features.get('yawn_frequency', 0.0)
        
        soma_reasons = []
        if jitter > HEAD_JITTER_TREMOR_THRESHOLD:
            soma_reasons.append(f"head micro-tremors (Jitter: {jitter:.2f})")
        if blinks > 24.0:
            soma_reasons.append(f"elevated blink rate ({blinks:.1f}/min)")
        if yawns > 0:
            soma_reasons.append(f"yawning activity ({yawns:.1f}/min)")
            
        if soma_reasons:
            paragraphs.append(
                f"SOMATOMOTOR LOAD: Behavioral tracking detects {' and '.join(soma_reasons)} "
                f"(Blinks: {blinks:.1f}/min, Jitter: {jitter:.2f})."
            )
        else:
            paragraphs.append(
                f"BEHAVIORAL FOCUS: Blink rate ({blinks:.1f}/min) and head stability "
                f"(Jitter: {jitter:.2f}) remain within steady baseline bounds."
            )
            
        # 3. Affective/Emotional Pathway
        emotion_probs = {
            'Happy': features.get('prob_happy', 0.0),
            'Fear': features.get('prob_fear', 0.0),
            'Angry': features.get('prob_angry', 0.0),
            'Sad': features.get('prob_sad', 0.0),
            'Surprise': features.get('prob_surprise', 0.0),
            'Disgust': features.get('prob_disgust', 0.0),
            'Neutral': features.get('prob_neutral', 0.0),
        }
        dom_emotion, dom_prob = max(emotion_probs.items(), key=lambda x: x[1])
        valence = live_context.get('valence', 0.0)
        arousal = live_context.get('arousal', 0.0)
        
        neg_val = (
            emotion_probs['Fear']
            + emotion_probs['Angry']
            + emotion_probs['Sad']
            + emotion_probs['Disgust']
        )
        if neg_val > 0.35 or emotion_probs['Surprise'] > 0.45:
            other_active = [
                f"{name} ({p*100:.0f}%)"
                for name, p in sorted(emotion_probs.items(), key=lambda x: x[1], reverse=True)
                if name not in ('Neutral', dom_emotion) and p > 0.15
            ]
            if other_active:
                paragraphs.append(
                    f"AFFECTIVE STRAIN: Dominant emotion is {dom_emotion} ({dom_prob*100:.0f}%), "
                    f"accompanied by {', '.join(other_active)}; live Valence is {valence:+.2f} and Arousal is {arousal:+.2f}."
                )
            else:
                paragraphs.append(
                    f"AFFECTIVE STRAIN: Dominant emotion is {dom_emotion} ({dom_prob*100:.0f}%); "
                    f"live Valence is {valence:+.2f} and Arousal is {arousal:+.2f}."
                )
        elif emotion_probs['Happy'] > 0.4:
            paragraphs.append(
                f"POSITIVE AFFECT: Dominant emotion is {dom_emotion} ({dom_prob*100:.0f}%) "
                f"with live Valence {valence:+.2f} and Arousal {arousal:+.2f}, indicating low affective tension."
            )
        else:
            paragraphs.append(
                f"AFFECTIVE BASELINE: Dominant emotion is {dom_emotion} ({dom_prob*100:.0f}%) "
                f"with live Valence {valence:+.2f} and Arousal {arousal:+.2f}."
            )
            
        return "\n\n".join(paragraphs)
