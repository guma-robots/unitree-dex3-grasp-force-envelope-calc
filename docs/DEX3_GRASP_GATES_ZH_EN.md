# Dex3-1 Grasp Force & Friction-Cone Gate Spec (ZH / EN)

Static manipulation safety checks enforced by `unitree-dex3-grasp` (`v1.0.0`).

## 1. Coulomb Friction-Cone & Slip Margin / 库仑摩擦锥与防滑安全余量

1. Required tangential lift force is `F_tan = object_mass_kg * (9.80665 + lift_accel_mps2)`.
2. Maximum static friction capacity across the three fingers is `F_cap = friction_coeff * sum(finger_normal_forces_n)`.
3. Safety factor `SF = F_cap / F_tan` must satisfy `SF >= 1.50` (`REJECT` below `1.50`; `WARN` if slip utilization `F_tan / F_cap > 0.60`).

## 2. Finger Force, Joint Torque & CoM Tipping / 单指力矩与偏心重心校验

1. Peak per-finger normal force must satisfy `max(F_n) <= 18.0 N`.
2. Peak phalanx torque `max(F_n) * lever_arm_m` must satisfy `<= 1.60 Nm` (`WARN` above `85%`).
3. Center-of-mass tipping ratio `(F_tan * com_offset_m) / (F_cap * 0.5 * grasp_span_m)` must stay `<= 0.65`.
