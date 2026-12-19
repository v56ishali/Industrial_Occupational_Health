import numpy as np
import time
from scipy.signal import butter, filtfilt, find_peaks
from scipy.interpolate import CubicSpline
from AI_Stress_Detection.modules.landmarks import LandmarkExtractor

class RPPGAnalyzer:
    """
    Advanced Physiological Profiler.
    Extracts physiological metrics from facial video frames:
    - BVP waveform using the CHROM (Chrominance-based rPPG) method.
    - Heart Rate (BPM) via FFT frequency analysis.
    - Respiratory Rate (BPM) via low-frequency RSA modulation analysis.
    - Baevsky's Stress Index (SI) using peak-to-peak interval histograms.
    - HRV Features (SDNN, RMSSD).
    """
    def __init__(self, buffer_size=250, fps=30.0):
        self.buffer_size = buffer_size
        self.fps = fps
        
        # Color channels buffers
        self.r_values = []
        self.g_values = []
        self.b_values = []
        self.timestamps = []
        
        # BVP waveform output buffer
        self.bvp_signal = np.zeros(buffer_size)
        
        # Physiological state (None until enough real IBI peaks are observed in LIVE rPPG)
        self.bpm = 72.0
        self.resp_rate = 16.0 # Breaths per minute
        self.sdnn = None
        self.rmssd = None
        self.baevsky_si = None
        
        # Peak tracking
        self.ibi_list = []
        self.valid_ibi_list = []
        self.last_sim_time = time.time()
        self.sim_phase = 0.0
        self.sim_resp_phase = 0.0
        self.is_simulated = True
        self.rppg_status = "SIMULATED PULSE: waiting for face"
        self.hr_quality = "noisy"
        self.fft_prominence = 0.0
        self.was_simulated = True

    def _butter_bandpass(self, data, lowcut, highcut, fs=None, order=3):
        """Applies a Butterworth bandpass filter to data at the given sampling rate fs."""
        sample_rate = float(fs) if fs is not None else float(self.fps)
        nyq = 0.5 * sample_rate
        low = max(0.01, lowcut / nyq)
        high = min(0.99, highcut / nyq)
        if low >= high:
            return data - np.mean(data)
        b, a = butter(order, [low, high], btype='band')
        padlen = 3 * max(len(a), len(b))
        if len(data) <= padlen:
            return data - np.mean(data)
        return filtfilt(b, a, data)

    def extract_rgb_means(self, frame, coords):
        """Extracts spatial averages of Red, Green, and Blue channels from forehead and cheeks."""
        forehead, _ = LandmarkExtractor.get_roi_pixels(frame, coords, LandmarkExtractor.FOREHEAD_ROI)
        l_cheek, _ = LandmarkExtractor.get_roi_pixels(frame, coords, LandmarkExtractor.LEFT_CHEEK_ROI)
        r_cheek, _ = LandmarkExtractor.get_roi_pixels(frame, coords, LandmarkExtractor.RIGHT_CHEEK_ROI)
        
        means = []
        if forehead is not None:
            means.append(forehead)
        if l_cheek is not None:
            means.append(l_cheek)
        if r_cheek is not None:
            means.append(r_cheek)
            
        if len(means) > 0:
            avg_bgr = np.mean(means, axis=0)
            return float(avg_bgr[2]), float(avg_bgr[1]), float(avg_bgr[0]) # BGR -> R, G, B
        return None

    def update(self, frame, coords=None):
        """
        Updates physiological metrics using the CHROM rPPG algorithm.
        
        Args:
            frame (numpy.ndarray): BGR image frame.
            coords (numpy.ndarray): Scaled facial landmarks (468, 2).
            
        Returns:
            dict: Comprehensive autonomic physiological metrics.
        """
        current_time = time.time()
        rgb = None
        
        if coords is not None and frame is not None:
            rgb = self.extract_rgb_means(frame, coords)
            
        if rgb is not None:
            # 1. CHROMINANCE (CHROM) PIPELINE
            r_val, g_val, b_val = rgb
            self.r_values.append(r_val)
            self.g_values.append(g_val)
            self.b_values.append(b_val)
            self.timestamps.append(current_time)
            
            # Maintain sliding window buffer
            if len(self.r_values) > self.buffer_size:
                self.r_values.pop(0)
                self.g_values.pop(0)
                self.b_values.pop(0)
                self.timestamps.pop(0)
                
            # Need at least 60 frames to begin signal separation
            if len(self.r_values) >= 60:
                if self.was_simulated:
                    # Clear simulated HRV/SI values on transition to LIVE rPPG so real peaks must populate them
                    self.sdnn = None
                    self.rmssd = None
                    self.baevsky_si = None
                    self.was_simulated = False

                self.is_simulated = False
                self.rppg_status = "LIVE rPPG"

                t_arr = np.array(self.timestamps, dtype=float)
                duration = max(t_arr[-1] - t_arr[0], 1e-3)
                actual_fps = float(np.clip((len(t_arr) - 1) / duration, 5.0, 60.0))

                # Resample RGB buffers onto a uniform time grid at actual_fps so uneven GUI timing doesn't distort FFT/IBIs
                t_uniform = np.linspace(t_arr[0], t_arr[-1], len(t_arr))
                r_arr = np.interp(t_uniform, t_arr, np.array(self.r_values, dtype=float))
                g_arr = np.interp(t_uniform, t_arr, np.array(self.g_values, dtype=float))
                b_arr = np.interp(t_uniform, t_arr, np.array(self.b_values, dtype=float))
                
                # Detrend signals via moving division
                r_norm = r_arr / (np.mean(r_arr) + 1e-6)
                g_norm = g_arr / (np.mean(g_arr) + 1e-6)
                b_norm = b_arr / (np.mean(b_arr) + 1e-6)
                
                # CHROM Projection: X = 3*Rn - 2*Gn, Y = 1.5*Rn + Gn - 1.5*Bn
                x_chrom = 3.0 * r_norm - 2.0 * g_norm
                y_chrom = 1.5 * r_norm + g_norm - 1.5 * b_norm
                
                # Alpha projection: S = X - alpha * Y where alpha = std(X)/std(Y)
                alpha = np.std(x_chrom) / (np.std(y_chrom) + 1e-6)
                chrom_signal = x_chrom - alpha * y_chrom
                
                # Apply Butterworth Bandpass Filter (0.75 - 2.5 Hz -> 45 to 150 BPM) at actual_fps
                filtered_bvp = self._butter_bandpass(chrom_signal, lowcut=0.75, highcut=2.5, fs=actual_fps)
                
                # Standardize BVP signal scale for visualization
                bvp_span = np.max(filtered_bvp) - np.min(filtered_bvp)
                norm_bvp = (filtered_bvp - np.min(filtered_bvp)) / (bvp_span + 1e-6)
                self.bvp_signal = (norm_bvp * 2.0) - 1.0
                
                # Fast Fourier Transform (FFT) for Heart Rate (BPM) & peak prominence quality
                n = len(self.bvp_signal)
                freqs = np.fft.fftfreq(n, d=1.0 / actual_fps)
                fft_vals = np.abs(np.fft.fft(self.bvp_signal))
                
                valid_idx = np.where((freqs >= 0.75) & (freqs <= 2.5))[0]
                if len(valid_idx) > 0:
                    band_fft = fft_vals[valid_idx]
                    peak_local_idx = int(np.argmax(band_fft))
                    peak_val = float(band_fft[peak_local_idx])
                    median_val = float(np.median(band_fft)) + 1e-6
                    self.fft_prominence = peak_val / median_val
                    self.hr_quality = "good" if self.fft_prominence >= 2.8 else "noisy"

                    peak_freq = freqs[valid_idx[peak_local_idx]]
                    calculated_bpm = peak_freq * 60.0
                    self.bpm = 0.9 * self.bpm + 0.1 * calculated_bpm
                else:
                    self.fft_prominence = 0.0
                    self.hr_quality = "noisy"
                    
                # Cubic-upsample filtered BVP to ~120 Hz before find_peaks so IBIs aren't frame-quantized
                upsample_fs = 120.0
                n_up = max(len(t_uniform), int(round(duration * upsample_fs)) + 1)
                t_upsampled = np.linspace(t_uniform[0], t_uniform[-1], n_up)
                if len(t_uniform) >= 4:
                    cs = CubicSpline(t_uniform, self.bvp_signal)
                    bvp_upsampled = cs(t_upsampled)
                else:
                    bvp_upsampled = np.interp(t_upsampled, t_uniform, self.bvp_signal)

                min_peak_dist = max(2, int(upsample_fs * 0.40))
                peaks, _ = find_peaks(bvp_upsampled, distance=min_peak_dist)
                
                if len(peaks) > 1:
                    peak_times = t_upsampled[peaks]
                    ibis = np.diff(peak_times) * 1000.0  # IBIs in milliseconds
                    self.ibi_list = [float(x) for x in ibis]
                    valid_ibis = ibis[(ibis >= 450) & (ibis <= 1400)] # 43 to 133 BPM
                    if len(valid_ibis) > 0:
                        med_ibi = float(np.median(valid_ibis))
                        filtered_ibis = valid_ibis[np.abs(valid_ibis - med_ibi) <= 0.30 * med_ibi]
                    else:
                        filtered_ibis = valid_ibis
                    self.valid_ibi_list = [float(x) for x in filtered_ibis]
                    
                    if self.hr_quality == "good" and len(filtered_ibis) >= 6:
                        sdnn_cand = float(np.std(filtered_ibis))
                        rmssd_cand = float(np.sqrt(np.mean(np.diff(filtered_ibis) ** 2)))
                        # Reject physiologically implausible short-window HRV values (SDNN 8-120 ms, RMSSD >= 5 ms)
                        if (8.0 <= sdnn_cand <= 120.0) and (rmssd_cand >= 5.0):
                            self.sdnn = sdnn_cand
                            self.rmssd = rmssd_cand
                            self._calculate_baevsky_index(filtered_ibis)
                        else:
                            self.sdnn = None
                            self.rmssd = None
                            self.baevsky_si = None
                    else:
                        # HR quality is 'noisy' or fewer than 6 clean IBIs -> invalid (None -> '--')
                        self.sdnn = None
                        self.rmssd = None
                        self.baevsky_si = None
                else:
                    self.ibi_list = []
                    self.valid_ibi_list = []
                    self.sdnn = None
                    self.rmssd = None
                    self.baevsky_si = None
                        
                # RESPIRATORY RATE (RR) EXTRACTION at actual_fps
                resp_filtered = self._butter_bandpass(self.bvp_signal, lowcut=0.15, highcut=0.45, fs=actual_fps)
                n_resp = len(resp_filtered)
                resp_freqs = np.fft.fftfreq(n_resp, d=1.0 / actual_fps)
                resp_fft = np.abs(np.fft.fft(resp_filtered))
                
                valid_resp_idx = np.where((resp_freqs >= 0.15) & (resp_freqs <= 0.45))[0]
                if len(valid_resp_idx) > 0:
                    calculated_rr = resp_freqs[valid_resp_idx[np.argmax(resp_fft[valid_resp_idx])]] * 60.0
                    self.resp_rate = 0.92 * self.resp_rate + 0.08 * calculated_rr
            else:
                self.is_simulated = True
                self.was_simulated = True
                self.rppg_status = "SIMULATED PULSE: waiting for face"
                self._generate_simulated_pulse(current_time, clear_buffers=False)
        else:
            # 2. ACTIVE SIMULATION FALLBACK
            self.is_simulated = True
            self.was_simulated = True
            self.rppg_status = "SIMULATED PULSE: waiting for face"
            self._generate_simulated_pulse(current_time, clear_buffers=True)
            
        # Physical constraints check on BPM/Resp (no upper 180 clamp on SDNN/RMSSD; cap Baevsky at 500 and None if HRV invalid)
        self.bpm = float(np.clip(self.bpm, 50.0, 140.0))
        self.resp_rate = float(np.clip(self.resp_rate, 10.0, 26.0))
        if self.sdnn is None or self.rmssd is None:
            self.baevsky_si = None
        elif self.baevsky_si is not None:
            self.baevsky_si = float(min(self.baevsky_si, 500.0))
        
        return {
            "bvp_wave": self.bvp_signal.tolist(),
            "bvp_current": float(self.bvp_signal[-1]),
            "bpm": float(self.bpm),
            "hr_quality": self.hr_quality,
            "fft_prominence": float(self.fft_prominence),
            "sdnn": self.sdnn,
            "rmssd": self.rmssd,
            "respiratory_rate": float(self.resp_rate),
            "baevsky_index": self.baevsky_si,
            "raw_ibis": list(self.ibi_list),
            "valid_ibis": list(self.valid_ibi_list),
            "is_simulated": self.is_simulated,
            "rppg_status": self.rppg_status,
        }

    def _calculate_baevsky_index(self, ibis):
        """
        Calculates Baevsky's Stress Index (SI) on a set of IBI intervals.
        Formula: SI = AMo / (2 * Mo * dX)
        - Mo (Mode): Most common interval (in seconds).
        - AMo (Amplitude of Mode): % of intervals within Mo bin.
        - dX (Range/Variation): difference between max and min intervals (in seconds), floored at 30 ms.
        """
        if self.sdnn is None or self.rmssd is None or len(ibis) < 6:
            self.baevsky_si = None
            return

        # Create bins of width 50ms (0.05 seconds)
        bins = np.arange(np.min(ibis) - 25, np.max(ibis) + 75, 50)
        hist, bin_edges = np.histogram(ibis, bins=bins)
        
        if len(hist) == 0 or np.sum(hist) == 0:
            self.baevsky_si = None
            return
            
        max_idx = np.argmax(hist)
        # Mode: center of the bin containing the peak
        mo = (bin_edges[max_idx] + bin_edges[max_idx + 1]) / 2.0 / 1000.0 # convert to seconds
        
        # Amplitude of Mode (percentage of intervals falling in the peak bin)
        amo = hist[max_idx] / np.sum(hist) * 100.0
        
        # Range/Variation: max - min intervals in seconds, floored at 30 ms (0.030 s)
        dx = max((np.max(ibis) - np.min(ibis)) / 1000.0, 0.030)
            
        # Baevsky formula, capped at 500
        si = min(amo / (2.0 * mo * dx + 1e-6), 500.0)
        
        # Apply smooth update (initialize cleanly when transitioning from None)
        if self.baevsky_si is None:
            self.baevsky_si = float(si)
        else:
            self.baevsky_si = min(0.85 * self.baevsky_si + 0.15 * float(si), 500.0)

    def _generate_simulated_pulse(self, current_time, clear_buffers=True):
        """Generates simulated BVP and respiration pulses, with natural respiratory sinus arrhythmia (RSA)."""
        self.is_simulated = True
        self.rppg_status = "SIMULATED PULSE: waiting for face"
        self.hr_quality = "noisy"
        self.fft_prominence = 0.0
        dt = current_time - self.last_sim_time
        self.last_sim_time = current_time
        
        # Smoothly interpolate towards target simulated BPM
        target_bpm = getattr(self, "target_sim_bpm", 72.0)
        # Add a tiny bit of random walk noise to simulate natural variability
        noise = np.random.normal(0, 0.05)
        self.bpm = 0.92 * self.bpm + 0.08 * target_bpm + noise
        self.bpm = np.clip(self.bpm, 50.0, 140.0)
        
        # Respiration rate relates to cognitive state (higher HR = faster breathing)
        target_rr = 12.0 + (self.bpm - 60.0) * 0.2
        self.resp_rate = 0.98 * self.resp_rate + 0.02 * target_rr
        
        # Respiration phase
        self.sim_resp_phase += 2.0 * np.pi * (self.resp_rate / 60.0) * dt
        if self.sim_resp_phase > 2.0 * np.pi:
            self.sim_resp_phase -= 2.0 * np.pi
            
        # Respiratory Sinus Arrhythmia (RSA): breathing modulates heart rate phase
        # Inhale = heart rate speeds up, Exhale = slows down
        rsa_modulation = 0.08 * np.sin(self.sim_resp_phase)
        modulated_hr = self.bpm * (1.0 + rsa_modulation)
        
        # BVP phase
        freq_hz = modulated_hr / 60.0
        self.sim_phase += 2.0 * np.pi * freq_hz * dt
        if self.sim_phase > 2.0 * np.pi:
            self.sim_phase -= 2.0 * np.pi
            
        # Model standard blood pulse wave form
        bvp_val = np.sin(self.sim_phase) + 0.35 * np.sin(2.0 * self.sim_phase + 0.4)
        # Modulate amplitude with respiration chest movements (subtle amplitude variation)
        bvp_val = bvp_val * (1.0 + 0.1 * np.sin(self.sim_resp_phase))
        
        # Normalize to [-1.0, 1.0]
        bvp_val = (bvp_val - (-1.5)) / (1.5 - (-1.5)) * 2.0 - 1.0
        
        # Roll buffer
        self.bvp_signal = np.roll(self.bvp_signal, -1)
        self.bvp_signal[-1] = bvp_val
        
        # Synthesize realistic corresponding HRV and Baevsky indices
        # Higher HR = lower SDNN, higher Baevsky Stress Index
        target_sdnn = 60.0 - (self.bpm - 70.0) * 1.6 + np.random.normal(0, 1.0)
        target_rmssd = 50.0 - (self.bpm - 70.0) * 1.3 + np.random.normal(0, 1.0)
        
        self.sdnn = target_sdnn if self.sdnn is None else (0.95 * self.sdnn + 0.05 * target_sdnn)
        self.rmssd = target_rmssd if self.rmssd is None else (0.95 * self.rmssd + 0.05 * target_rmssd)
        
        # Baevsky Index maps to heart rate elevation and low HRV
        target_si = 80.0 + (self.bpm - 68.0) * 8.0 + (50.0 - self.sdnn) * 4.0
        self.baevsky_si = target_si if self.baevsky_si is None else (0.95 * self.baevsky_si + 0.05 * target_si)
        
        # Reset color buffers only when no face/ROI is present (preserve buffering frames 1..59)
        if clear_buffers:
            self.r_values.clear()
            self.g_values.clear()
            self.b_values.clear()
            self.timestamps.clear()
