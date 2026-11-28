import numpy as np

class EdgeSecurityNode:
    """
    Phát hiện bão hòa cảm biến CMOS cục bộ (Tấn công Laser)
    và phân biệt với ánh sáng tự nhiên diện rộng.
    """
    def __init__(self, saturation_threshold=250, laser_area_ratio_max=0.15):
        self.sat_threshold = saturation_threshold
        self.laser_area_max = laser_area_ratio_max

    def inspect_optical_frame(self, frame_matrix):
        frame = np.asarray(frame_matrix, dtype=np.float32)
        total_pixels = frame.size
        saturated_pixels = np.sum(frame >= self.sat_threshold)
        sat_ratio = saturated_pixels / (total_pixels + 1e-12)

        # Tia laser tập trung năng lượng cực cao vào một điểm nhỏ (< 15% khung hình)
        # Trong khi chói nắng tự nhiên làm sáng đều diện rộng (> 15% khung hình)
        if 0.005 < sat_ratio <= self.laser_area_max:
            return {
                "is_safe": False,
                "saturation_ratio": round(float(sat_ratio), 4),
                "verdict": "OPTO_ELECTRONIC_LASER_INJECTION"
            }
        return {
            "is_safe": True,
            "saturation_ratio": round(float(sat_ratio), 4),
            "verdict": "CLEAN"
        }
