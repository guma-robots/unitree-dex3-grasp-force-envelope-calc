"""Zero-dependency Unitree G1 + Dex3-1 three-finger grasp force envelope & slip calculator."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional


GRAVITY_MPS2 = 9.80665

# Conservative static fingertip/phalanx envelope specs for three-finger Dex3-1
DEX3_DEFAULT_LIMITS: Dict[str, float] = {
    "max_finger_normal_n": 18.0,   # per-finger normal grip cap (3 fingers total = 54 N)
    "max_joint_torque_nm": 1.60,   # single finger base/phalanx torque cap
    "default_lever_arm_m": 0.045,  # effective moment arm from finger axis to pad contact
    "min_safety_factor": 1.50,     # Coulomb friction-cone static safety margin
    "max_com_torque_ratio": 0.65,  # tipping moment vs. grasp span restoring moment
}


@dataclass
class Dex3GraspReport:
    task_name: str
    object_mass_kg: float
    lift_accel_mps2: float
    friction_coeff: float
    normal_forces_n: List[float]
    required_tangential_n: float
    friction_capacity_n: float
    friction_safety_factor: float
    slip_ratio: float
    max_finger_torque_nm: float
    com_tipping_ratio: float
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"Unitree G1 + Dex3-1 Grasp Force Envelope [{self.status}]",
            f"  Task / Payload   : {self.task_name} | mass={self.object_mass_kg:.3f} kg | a_lift={self.lift_accel_mps2:.2f} m/s^2 | mu={self.friction_coeff:.2f}",
            f"  Friction Margin  : F_tan={self.required_tangential_n:.2f} N vs cap={self.friction_capacity_n:.2f} N (SF={self.friction_safety_factor:.2f}, slip={self.slip_ratio:.3f})",
            f"  Torque & CoM     : peak_phalanx_tau={self.max_finger_torque_nm:.3f} Nm | com_tipping_ratio={self.com_tipping_ratio:.3f}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _finite_float(val: Any, context: str, *, allow_zero: bool = False) -> float:
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{context}: expected finite number, got '{val}'.") from exc
    if not math.isfinite(f):
        raise ValueError(f"{context}: non-finite NaN/Inf value (fail-closed).")
    if allow_zero and f < 0.0:
        raise ValueError(f"{context}: must be >= 0, got {f}.")
    if not allow_zero and f <= 0.0:
        raise ValueError(f"{context}: must be > 0, got {f}.")
    return f


def evaluate_grasp_dict(
    data: Dict[str, Any],
    *,
    min_safety_factor: float = DEX3_DEFAULT_LIMITS["min_safety_factor"],
    max_finger_normal_n: float = DEX3_DEFAULT_LIMITS["max_finger_normal_n"],
    max_joint_torque_nm: float = DEX3_DEFAULT_LIMITS["max_joint_torque_nm"],
    max_com_torque_ratio: float = DEX3_DEFAULT_LIMITS["max_com_torque_ratio"],
) -> Dex3GraspReport:
    if not isinstance(data, dict):
        raise ValueError("Grasp config JSON must be an object.")

    task_name = str(data.get("task_name") or "dex3_grasp_eval").strip()
    mass_kg = _finite_float(data.get("object_mass_kg"), "object_mass_kg")
    a_lift = _finite_float(data.get("lift_accel_mps2", 1.5), "lift_accel_mps2", allow_zero=True)
    mu = _finite_float(data.get("friction_coeff"), "friction_coeff")
    lever_m = _finite_float(data.get("lever_arm_m", DEX3_DEFAULT_LIMITS["default_lever_arm_m"]), "lever_arm_m")
    com_offset_m = _finite_float(data.get("com_offset_m", 0.0), "com_offset_m", allow_zero=True)
    grasp_span_m = _finite_float(data.get("grasp_span_m", 0.065), "grasp_span_m")
    sf_min = _finite_float(min_safety_factor, "min_safety_factor")
    f_cap = _finite_float(max_finger_normal_n, "max_finger_normal_n")
    tau_cap = _finite_float(max_joint_torque_nm, "max_joint_torque_nm")
    com_cap = _finite_float(max_com_torque_ratio, "max_com_torque_ratio")

    raw_forces = data.get("finger_normal_forces_n")
    if not isinstance(raw_forces, (list, tuple)) or len(raw_forces) != 3:
        raise ValueError("finger_normal_forces_n must be a 3-element list [thumb, index, middle] in Newtons.")
    forces_n = [_finite_float(v, f"finger_normal_forces_n[{i}]", allow_zero=True) for i, v in enumerate(raw_forces)]

    total_normal = sum(forces_n)
    if total_normal <= 0.0:
        raise ValueError("Total normal grip force across 3 Dex3-1 fingers must be > 0 N.")

    warnings: List[str] = []
    rejects: List[str] = []

    req_tan = mass_kg * (GRAVITY_MPS2 + a_lift)
    fric_cap = mu * total_normal
    safety_factor = fric_cap / req_tan
    slip_ratio = req_tan / fric_cap

    if safety_factor < 1.0:
        rejects.append(
            f"Payload slips immediately: required tangential load {req_tan:.2f} N > Coulomb limit {fric_cap:.2f} N (SF={safety_factor:.2f} < 1.0)."
        )
    elif safety_factor < sf_min:
        rejects.append(
            f"Insufficient slip margin: SF={safety_factor:.2f} < {sf_min:.2f} minimum static safety factor."
        )
    elif slip_ratio > 0.60:
        warnings.append(f"Elevated tangential slip utilization {slip_ratio:.2f}; increase normal pinch or surface friction.")

    max_f = max(forces_n)
    if max_f > f_cap:
        rejects.append(
            f"Finger normal force {max_f:.2f} N exceeds Dex3-1 single-finger cap {f_cap:.2f} N."
        )

    peak_tau = max_f * lever_m
    if peak_tau > tau_cap:
        rejects.append(
            f"Required finger joint torque {peak_tau:.3f} Nm exceeds Dex3-1 phalanx cap {tau_cap:.3f} Nm (lever={lever_m:.3f} m)."
        )
    elif peak_tau > 0.85 * tau_cap:
        warnings.append(f"Peak finger joint torque {peak_tau:.3f} Nm exceeds 85% of {tau_cap:.2f} Nm cap.")

    # CoM offset tipping moment vs. grasp span restoring capacity
    tipping_moment = req_tan * com_offset_m
    restoring_capacity = max(1e-6, fric_cap * (0.5 * grasp_span_m))
    com_ratio = tipping_moment / restoring_capacity
    if com_ratio > com_cap:
        rejects.append(
            f"CoM offset ({com_offset_m*1000:.1f} mm) induces excessive tipping moment ratio {com_ratio:.2f} > {com_cap:.2f}."
        )
    elif com_ratio > 0.75 * com_cap:
        warnings.append(f"CoM tipping ratio {com_ratio:.2f} approaches {com_cap:.2f} limit; re-center grasp closer to CoM.")

    if min(forces_n) == 0.0:
        warnings.append("One finger applies 0.0 N (2-finger pinch mode); verify torsional stability.")

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return Dex3GraspReport(
        task_name=task_name,
        object_mass_kg=round(mass_kg, 4),
        lift_accel_mps2=round(a_lift, 3),
        friction_coeff=round(mu, 3),
        normal_forces_n=[round(v, 3) for v in forces_n],
        required_tangential_n=round(req_tan, 3),
        friction_capacity_n=round(fric_cap, 3),
        friction_safety_factor=round(safety_factor, 3),
        slip_ratio=round(slip_ratio, 3),
        max_finger_torque_nm=round(peak_tau, 4),
        com_tipping_ratio=round(com_ratio, 3),
        status=status,
        warnings=warnings,
        reject_reasons=rejects,
    )


def evaluate_grasp_json_text(text: str, **kwargs: Any) -> Dex3GraspReport:
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed grasp config JSON: {exc}") from exc
    return evaluate_grasp_dict(obj, **kwargs)


def evaluate_grasp_file(path: str | Path, **kwargs: Any) -> Dex3GraspReport:
    return evaluate_grasp_json_text(Path(path).read_text(encoding="utf-8"), **kwargs)


def build_demo_grasp_json() -> str:
    """Return a clean Unitree G1 + Dex3-1 bottle pick-and-lift grasp config."""
    demo = {
        "task_name": "g1_dex3_bottle_pick_demo",
        "object_mass_kg": 0.65,
        "lift_accel_mps2": 2.0,
        "friction_coeff": 0.55,
        "finger_normal_forces_n": [12.0, 6.5, 6.5],
        "lever_arm_m": 0.045,
        "com_offset_m": 0.008,
        "grasp_span_m": 0.068,
    }
    return json.dumps(demo, indent=2) + "\n"
