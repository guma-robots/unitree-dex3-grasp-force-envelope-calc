# Unitree G1 + Dex3-1 Grasp Force Envelope Calculator (`unitree-dex3-grasp-force-envelope-calc`)

<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-dex3-grasp-force-envelope-calc) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-dex3-grasp-force-envelope-calc) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-dex3-grasp-force-envelope-calc) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Dex3 Manipulation, Box Carrying & Lab Dev**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-dex3-grasp-force-envelope-calc) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-dex3-grasp-force-envelope-calc)
<!-- JIFUBAO_TOP_DESK:END -->

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_dex3_grasp.py)

**[中文文档](README_zh.md) · [Bilingual Dex3-1 Physics Spec](docs/DEX3_GRASP_GATES_ZH_EN.md) · [Interactive Project Page](https://guma-robots.github.io/unitree-dex3-grasp-force-envelope-calc/)**

A pure-Python, zero-dependency static calculator for Unitree `G1 + Dex3-1` three-finger dexterous hand researchers. Before teleoperating or deploying manipulation policies on real payloads, check whether your target object weight, vertical lift acceleration, Coulomb friction coefficient, finger normal forces `[thumb, index, middle]`, phalanx torque limit, and center-of-mass (CoM) offset stay inside safe non-slip and mechanical boundaries.

<!-- HERO_VISUAL_30S:START -->
> **30-Second Unitree G1 + Dex3-1 Check:** `git clone https://github.com/guma-robots/unitree-dex3-grasp-force-envelope-calc.git && cd unitree-dex3-grasp-force-envelope-calc && PYTHONPATH=src python3 -m unitree_dex3_grasp.cli demo` · [DAQ Center Workbench](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-dex3-grasp-force-envelope-calc) · [G1 / Dex3 Hardware Quote (GUMA)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-dex3-grasp-force-envelope-calc) · [48-Pt Used G1 (JiFuBao)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-dex3-grasp-force-envelope-calc)
<!-- HERO_VISUAL_30S:END -->

## Static Grasp Envelope Gates

| Check Dimension | Default Dex3-1 Threshold | Gate Outcome |
|---|---|---|
| Coulomb Friction Safety Factor | `mu * sum(F_n) / (m * (g + a_lift)) >= 1.50` | `< 1.50` rejects (`exit 1`); slip ratio `> 0.60` warns |
| Single-Finger Normal Force | `max(F_n) <= 18.0 N` | `> 18.0 N` rejects (`exit 1`) |
| Phalanx Joint Torque (`F_tip * lever`) | `<= 1.60 Nm` (warn `> 85%`) | `> 1.60 Nm` rejects (`exit 1`) |
| CoM Offset Tipping Ratio | `F_tan * com_offset / (mu * sum(F_n) * span / 2) <= 0.65` | `> 0.65` rejects (`exit 1`) |
| Two-Finger Pinch & Fail-Closed Guard | Warns if one finger is `0 N`; rejects `NaN`/`Inf` or `<= 0` mass | `ERROR` (`exit 2`) / `WARN` |

## Quick Start

Run directly with Python 3.9+ standard library only:

```bash
git clone https://github.com/guma-robots/unitree-dex3-grasp-force-envelope-calc.git
cd unitree-dex3-grasp-force-envelope-calc
PYTHONPATH=src python -m unitree_dex3_grasp.cli demo
```

Evaluate the bundled reagent bottle lift sample vs. the oily metal slip/torque rejection case:

```bash
PYTHONPATH=src python -m unitree_dex3_grasp.cli evaluate --input examples/dex3_bottle_lift_pass.json
PYTHONPATH=src python -m unitree_dex3_grasp.cli evaluate --input examples/oily_slip_torque_reject.json --format json
```

Run all 12 unit tests (`unittest` or `pytest`):

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## GUMA Robots Engineering & Pre-Owned Hardware Portal

This repository contains 100% standalone open-source MIT grasp verification tooling. For DAQ teleop inspection, robot/scene demos, motion checks, or tested pre-owned Unitree `G1 EDU + Dex3-1` hardware:

| Workbench / Resource | Purpose | Access |
|---|---|---|
| DAQ Center (No-Login Web Demo) | Teleop & manipulation episode audit portal | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| Robots Studio (No-Login Web Demo) | Unitree G1 + Dex3-1 scene configuration preview | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| Motion Studio (No-Login Web Demo) | Whole-body motion & trajectory check demo | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| GUMA Robots Global Site | Unitree G1 / R1 / Go2 / B2 / H2 integration & export | [goomrobot.com](https://goomrobot.com/) |
| JiFuBao (Guangzhou Xiawa Tech) | 48-point used robot & hand inspection + 212-SKU index | [robsbao.com](https://robsbao.com/) |
| Sim2Real Preflight Dataset | Public Unitree deployment preflight benchmark on Hugging Face | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## Contact & Maintainers

Maintained by GUMA Robots Engineering (Shanghai GUMA Robots Co., Ltd. / Guangzhou Xiawa Technology Co., Ltd.):
1. Email (China / Global): `hi@lllrobots.com` · `hello@info.robotandpet.com`
2. Phone / WhatsApp: `400-160-6010` (GUMA Robots) · `400-110-1606` (JiFuBao) · `+86 199 0379 9558`
3. Security & physics calculation reports: see [SECURITY.md](SECURITY.md)
