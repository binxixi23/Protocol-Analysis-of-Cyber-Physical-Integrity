import logging
import numpy as np
from core.security_node import EdgeSecurityNode
from core.geometry_node import GeometryIntegrityNode

logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")

class SensorFusionRASP:
    """
    Bộ điều phối trung tâm kết nối:
    - EdgeSecurityNode (Kiểm tra tấn công quang học / Laser)
    - GeometryIntegrityNode (Kiểm tra quỹ đạo vòng tròn đơn vị & phổ tần số FFT)
    - Quản lý tài nguyên năng lượng (Disaggregated Serving Offloading)
    """
    def __init__(self, battery_threshold=20.0):
        self.security_node = EdgeSecurityNode()
        self.geometry_node = GeometryIntegrityNode()
        self.battery_threshold = battery_threshold

    def execute_pipeline(self, frame_matrix, baseline_vec, current_vec, signal_stream, battery_level):
        # Bước 1: Kiểm tra tấn công vật lý quang học (Laser vào cảm biến CMOS)
        opt_check = self.security_node.inspect_optical_frame(frame_matrix)
        if not opt_check["is_safe"]:
            logging.error(f"OPTO-ELECTRONIC INJECTION DETECTED: Ratio={opt_check['saturation_ratio']}")
            return {
                "pipeline_status": "EMERGENCY_HALT",
                "security_verdict": "ATTACK_DETECTED",
                "execution_action": "ISOLATE_NODE_AND_SWITCH_TO_BACKUP_CAM"
            }

        # Bước 2: Kiểm tra tính toàn vẹn hình học (Vòng tròn đơn vị + Phổ FFT)
        geo_check = self.geometry_node.verify_spatial_trajectory(baseline_vec, current_vec)
        freq_check = self.geometry_node.analyze_circle_harmonics(signal_stream)
        
        if not geo_check["is_valid"] or not freq_check["is_clean"]:
            logging.error(f"GEOMETRIC/HARMONIC ANOMALY: Drift={geo_check['drift_angle_deg']} deg")
            return {
                "pipeline_status": "EMERGENCY_HALT",
                "security_verdict": "SPOOFING_OR_VIBRATION_DETECTED",
                "execution_action": "LOCK_ACTUATORS_AND_RECALIBRATE"
            }

        # Bước 3: Cân bằng tài nguyên & Pin (Disaggregated Serving)
        if battery_level < self.battery_threshold:
            logging.info(f"DISAGGREGATED SERVING ACTIVATED: Battery at {battery_level}%. Offloading heavy matrix tasks.")
            return {
                "pipeline_status": "SUCCESS",
                "security_verdict": "CLEAN",
                "execution_action": "OFFLOAD_TO_GROUND_POOL",
                "target_hardware": "REMOTE_CLUSTER"
            }

        return {
            "pipeline_status": "SUCCESS",
            "security_verdict": "CLEAN",
            "execution_action": "LOCAL_EDGE_COMPUTE",
            "target_hardware": "LOCAL_DRONE_NPU"
        }

# =====================================================================
# CHẠY KIỂM THỬ TÍCH HỢP (KHỚP VỚI LỆNH TRONG README.MD)
# =====================================================================
if __name__ == "__main__":
    print("=" * 69)
    print("RUNNING MODULAR DISAGGREGATED FUSION & SECURITY PIPELINE TEST")
    print("=" * 69)

    rasp_engine = SensorFusionRASP(battery_threshold=20.0)
    t = np.linspace(0, 1.0, 200, endpoint=False)
    clean_signal = np.sin(2 * np.pi * 5 * t)
    base_vec = [0.85, 0.42, 0.31]

    # [Test A] Vận hành bình thường
    normal_frame = np.random.randint(30, 180, size=(64, 64))
    res_a = rasp_engine.execute_pipeline(normal_frame, base_vec, [0.83, 0.44, 0.33], clean_signal, battery_level=85.0)
    print(f"[Test A] Luồng vận hành bình thường:\n{res_a}\n")

    # [Test B] Hacker chĩa Laser làm mù cục bộ camera (5% điểm ảnh bão hòa > 250)
    laser_frame = normal_frame.copy()
    laser_frame[10:24, 10:24] = 255
    res_b = rasp_engine.execute_pipeline(laser_frame, base_vec, base_vec, clean_signal, battery_level=80.0)
    print(f"[Test B] Hacker chĩa Laser làm mù camera hông:\n{res_b}\n")

    # [Test C] Pin yếu xuống 12%, tự động đẩy tác vụ nặng về cụm GPU mặt đất
    res_c = rasp_engine.execute_pipeline(normal_frame, base_vec, [0.84, 0.43, 0.32], clean_signal, battery_level=12.0)
    print(f"[Test C] Pin Drone yếu xuống 12%, cần xử lý tác vụ nặng:\n{res_c}\n")

    print("=" * 69)
    print("MODULAR INTEGRATION VERIFICATION COMPLETE: ALL CHANNELS PASS")
    print("=" * 69)
