# 宇树 G1 + Dex3-1 灵巧手抓取力包络与防滑脱校核工具 (`unitree-dex3-grasp-force-envelope-calc`)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_dex3_grasp.py)

**[English README](README.md) · [中英双语力学规范](docs/DEX3_GRASP_GATES_ZH_EN.md) · [在线项目页](https://guma-robots.github.io/unitree-dex3-grasp-force-envelope-calc/)**

零第三方依赖的纯 Python 静态校核命令行工具，面向使用宇树 `G1 + Dex3-1` 三指灵巧手的具身操作与遥操数采实验室。上真机抓举前，输入物体质量、垂直抬升加速度、接触摩擦系数 `mu`、三指正压力 `[拇指, 食指, 中指]`、指节力臂与重心偏置，一键核算库仑摩擦锥防滑安全余量、单指极限扭矩与偏心倾覆风险。

## 默认抓取力学校验闸门

| 检查维度 | 默认 Dex3-1 安全阈值 | 拦截或告警策略 |
|---|---|---|
| 库仑摩擦安全系数（`SF`） | `mu * sum(F_n) / (m * (g + a_lift)) >= 1.50` | 低于 `1.50` 直接 `REJECT`（退出码 `1`）；滑移比 `> 0.60` 触发 `WARN` |
| 单指正压力上限 | `max(F_n) <= 18.0 N` | 超出 `18.0 N` 直接 `REJECT` |
| 指节力矩限幅（`F_tip * lever`） | `<= 1.60 Nm`（超过 `85%` 告警） | 超出 `1.60 Nm` 直接 `REJECT` |
| 偏心重心倾覆比 | `F_tan * com_offset / (mu * sum(F_n) * span / 2) <= 0.65` | 超出 `0.65` 直接 `REJECT` |
| 二指捏持与数值完整性 | 任一指 `0 N` 发扭转告警；拦截 `NaN`/`Inf`/非正质量 | `ERROR`（退出码 `2`）/ `WARN` |

## 快速上手

只需 Python 3.9+ 标准库即可直接运行：

```bash
git clone https://github.com/guma-robots/unitree-dex3-grasp-force-envelope-calc.git
cd unitree-dex3-grasp-force-envelope-calc
PYTHONPATH=src python -m unitree_dex3_grasp.cli demo
```

分别实测仓库自带的试剂瓶抓举合格案例与低摩擦高偏心金属件驳回案例：

```bash
PYTHONPATH=src python -m unitree_dex3_grasp.cli evaluate --input examples/dex3_bottle_lift_pass.json
PYTHONPATH=src python -m unitree_dex3_grasp.cli evaluate --input examples/oily_slip_torque_reject.json --format json
```

运行 12 项单元测试：

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## 工程平台与二手机型核验入口

本仓库全部代码均为 MIT 开源静态抓取力学核算工具。如需体验遥操数采质检、整机配置或评估二手 `G1 EDU + Dex3-1` 灵巧手设备，可访问以下官方公开站点：

| 平台入口 | 用途说明 | 链接 |
|---|---|---|
| DAQ Center 免登录演示 | 遥操与灵巧手数采回合质检台 | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| Robots Studio 免登录演示 | 宇树整机与场景离线配置预览 | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| Motion Studio 免登录演示 | 动作序列预览与轨迹核验 | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| 鼓马机器人出海站 | Unitree G1 / R1 / Go2 / B2 / H2 整机出口与集采 | [goomrobot.com](https://goomrobot.com/) |
| 机复宝（广州夏蛙科技） | 48 项二手具身与灵巧手验机及 212 款行情 | [robsbao.com](https://robsbao.com/) |
| Hugging Face 基准数据集 | 公开 Unitree Sim2Real 预检数据集卡 | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## 联系与维护团队

由上海鼓马机器人有限公司 / 广州夏蛙科技有限公司工程团队维护：
1. 官方邮箱：`hi@lllrobots.com` · `hello@info.robotandpet.com`
2. 咨询热线：`400-160-6010`（鼓马机器人） · `400-110-1606`（机复宝） · WhatsApp `+86 199 0379 9558`
3. 安全与力学边界反馈：见 [SECURITY.md](SECURITY.md)
