import numpy as np

class GeometryIntegrityNode:
    """
    Khóa biên quỹ đạo trên vòng tròn đơn vị (Pythagoras + Cauchy-Schwarz)
    và phát hiện nhiễu tần số cao bằng Biến đổi Fourier (FFT).
    """
    def __init__(self, max_angle_drift_deg=15.0, freq_anomaly_threshold=0.35):
        self.max_drift_rad = np.radians(max_angle_drift_deg)
        self.freq_threshold = freq_anomaly_threshold

    def _normalize_to_unit_circle(self, vector):
        norm = np.linalg.norm(vector)
        return vector / norm if norm > 1e-12 else vector

    def verify_spatial_trajectory(self, baseline_vec, current_vec):
        u = self._normalize_to_unit_circle(np.asarray(baseline_vec, dtype=np.float64))
        v = self._normalize_to_unit_circle(np.asarray(current_vec, dtype=np.float64))

        cos_theta = np.clip(np.dot(u, v), -1.0, 1.0)
        angle_rad = np.arccos(cos_theta)
        chord_dist = np.linalg.norm(u - v)

        is_valid = bool(angle_rad <= self.max_drift_rad)
        return {
            "is_valid": is_valid,
            "drift_angle_deg": round(float(np.degrees(angle_rad)), 2),
            "chord_distance": round(float(chord_dist), 4),
            "verdict": "CLEAN" if is_valid else "GEOMETRIC_DRIFT_DETECTED"
        }

    def analyze_circle_harmonics(self, signal_stream, sampling_rate=200.0):
        signal = np.asarray(signal_stream, dtype=np.float64)
        n = len(signal)
        if n < 4:
            return {"is_clean": True, "verdict": "INSUFFICIENT_DATA"}

        centered_signal = signal - np.mean(signal)
        fft_values = np.fft.rfft(centered_signal)
        magnitudes = np.abs(fft_values)

        total_energy = np.sum(magnitudes**2) + 1e-12
        mid_idx = len(magnitudes) // 2
        high_freq_energy = np.sum(magnitudes[mid_idx:]**2)
        high_freq_ratio = high_freq_energy / total_energy

        is_clean = bool(high_freq_ratio <= self.freq_threshold)
        return {
            "is_clean": is_clean,
            "high_freq_noise_ratio": round(float(high_freq_ratio), 4),
            "verdict": "HARMONIC_STABLE" if is_clean else "HIGH_FREQ_SABOTAGE_DETECTED"
        }
