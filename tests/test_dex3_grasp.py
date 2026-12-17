import json
from pathlib import Path
import tempfile
import unittest

from unitree_dex3_grasp import (
    build_demo_grasp_json,
    cli_main,
    evaluate_grasp_dict,
    evaluate_grasp_json_text,
)


def _valid_grasp(**overrides) -> dict:
    d = {
        "task_name": "unit_test_grasp",
        "object_mass_kg": 0.50,
        "lift_accel_mps2": 1.5,
        "friction_coeff": 0.60,
        "finger_normal_forces_n": [10.0, 6.0, 6.0],
        "lever_arm_m": 0.045,
        "com_offset_m": 0.005,
        "grasp_span_m": 0.065,
    }
    d.update(overrides)
    return d


class TestDex3Grasp(unittest.TestCase):
    def test_01_demo_bottle_pick_passes(self) -> None:
        report = evaluate_grasp_json_text(build_demo_grasp_json())
        self.assertEqual(report.status, "PASS")
        self.assertGreaterEqual(report.friction_safety_factor, 1.5)
        self.assertLessEqual(report.max_finger_torque_nm, 1.60)
        self.assertLessEqual(report.com_tipping_ratio, 0.65)

    def test_02_low_friction_immediate_slip_rejected(self) -> None:
        # 1.2 kg -> req ~13.57 N, mu=0.20 * 22 N = 4.4 N -> SF < 1.0
        report = evaluate_grasp_dict(_valid_grasp(object_mass_kg=1.2, friction_coeff=0.20))
        self.assertEqual(report.status, "REJECT")
        self.assertLess(report.friction_safety_factor, 1.0)
        self.assertTrue(any("slips immediately" in r for r in report.reject_reasons))

    def test_03_insufficient_safety_factor_between_1_and_15_rejected(self) -> None:
        # 0.90 kg -> req 10.18 N; forces=[10, 6, 6] mu=0.55 -> cap=12.1 N -> SF=1.19 < 1.50
        report = evaluate_grasp_dict(_valid_grasp(object_mass_kg=0.90, friction_coeff=0.55))
        self.assertEqual(report.status, "REJECT")
        self.assertGreaterEqual(report.friction_safety_factor, 1.0)
        self.assertLess(report.friction_safety_factor, 1.5)

    def test_04_excessive_finger_normal_force_rejected(self) -> None:
        report = evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[22.0, 10.0, 10.0]))
        self.assertEqual(report.status, "REJECT")
        self.assertTrue(any("single-finger cap" in r for r in report.reject_reasons))

    def test_05_phalanx_joint_torque_exceeding_cap_rejected(self) -> None:
        # 18 N * 0.11 m = 1.98 Nm > 1.60 Nm cap
        report = evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[18.0, 9.0, 9.0], lever_arm_m=0.11))
        self.assertEqual(report.status, "REJECT")
        self.assertGreater(report.max_finger_torque_nm, 1.60)

    def test_06_large_com_offset_tipping_ratio_rejected(self) -> None:
        # 35 mm CoM offset with narrow 40 mm span -> tipping ratio > 0.65
        report = evaluate_grasp_dict(_valid_grasp(com_offset_m=0.035, grasp_span_m=0.040))
        self.assertEqual(report.status, "REJECT")
        self.assertGreater(report.com_tipping_ratio, 0.65)

    def test_07_elevated_slip_ratio_warns_when_above_060(self) -> None:
        # 0.72 kg * 11.307 = 8.14 N; cap = 0.60 * 22 = 13.2 N -> SF=1.62 (>=1.5) & slip=0.617 > 0.60 -> WARN
        report = evaluate_grasp_dict(_valid_grasp(object_mass_kg=0.72))
        self.assertEqual(report.status, "WARN")
        self.assertTrue(any("slip utilization" in w for w in report.warnings))

    def test_08_two_finger_pinch_zero_third_finger_warns(self) -> None:
        report = evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[11.0, 11.0, 0.0]))
        self.assertEqual(report.status, "WARN")
        self.assertTrue(any("2-finger pinch" in w for w in report.warnings))

    def test_09_wrong_finger_array_length_or_zero_sum_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[10.0, 10.0]))
        with self.assertRaises(ValueError):
            evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[0.0, 0.0, 0.0]))

    def test_10_nan_or_negative_mass_fails_closed(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_grasp_dict(_valid_grasp(object_mass_kg="nan"))
        with self.assertRaises(ValueError):
            evaluate_grasp_dict(_valid_grasp(object_mass_kg=-0.5))

    def test_11_high_phalanx_torque_above_85pct_warns(self) -> None:
        # 17.5 N * 0.082 m = 1.435 Nm (> 0.85 * 1.60 = 1.36 Nm, <= 1.60 Nm)
        report = evaluate_grasp_dict(_valid_grasp(finger_normal_forces_n=[17.5, 10.0, 10.0], lever_arm_m=0.082))
        self.assertEqual(report.status, "WARN")
        self.assertTrue(any("85%" in w for w in report.warnings))

    def test_12_cli_demo_evaluate_strict_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "pinch_warn.json"
            out_json = Path(tmp) / "report.json"
            p.write_text(json.dumps(_valid_grasp(finger_normal_forces_n=[11.0, 11.0, 0.0])), encoding="utf-8")
            self.assertEqual(cli_main(["demo"]), 0)
            self.assertEqual(cli_main(["evaluate", "--input", str(p), "--format", "json", "--out", str(out_json)]), 0)
            payload = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "WARN")
            self.assertEqual(cli_main(["evaluate", "--input", str(p), "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
