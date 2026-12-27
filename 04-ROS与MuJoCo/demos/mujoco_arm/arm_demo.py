#!/usr/bin/env python3
"""MuJoCo 2 自由度机械臂：正弦关节目标、无头渲染 GIF、轨迹对比图。"""
import argparse
import os
import sys
import time
from pathlib import Path

if "--viewer" in sys.argv:
    os.environ.setdefault("MUJOCO_GL", "glfw")
else:
    os.environ.setdefault("MUJOCO_GL", "egl")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import imageio.v3 as iio
import matplotlib.pyplot as plt
import mujoco
import numpy as np

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "arm_2dof.xml"
OUT = BASE / "outputs"
DURATION = 4.0
DT = 0.002
CONTROL_EVERY = 10  # 200 Hz 控制
FPS = 20


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--viewer", action="store_true", help="打开交互式 viewer（需要显示环境）")
    parser.add_argument("--duration", type=float, default=DURATION)
    return parser.parse_args()


def targets_at(t: float) -> np.ndarray:
    """两步正弦目标：主关节摆动，肘关节跟随。"""
    q1 = 0.4 + 0.55 * np.sin(2 * np.pi * 0.5 * t)
    q2 = -0.65 + 0.45 * np.sin(2 * np.pi * 0.5 * t)
    return np.array([q1, q2], dtype=float)


def run_viewer(model: mujoco.MjModel, data: mujoco.MjData, duration: float) -> None:
    with mujoco.viewer.launch_passive(model, data) as viewer:
        start = time.time()
        while viewer.is_running() and time.time() - start < duration:
            data.ctrl[:] = targets_at(time.time() - start)
            mujoco.mj_step(model, data)
            viewer.sync()
            time.sleep(DT)


def run_headless(model: mujoco.MjModel, data: mujoco.MjData, duration: float) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    renderer = mujoco.Renderer(model, height=360, width=480)
    camera = mujoco.MjvCamera()
    mujoco.mjv_defaultCamera(camera)
    camera.lookat = [0, 0, 0.55]
    camera.distance = 2.0
    camera.azimuth = 90
    camera.elevation = -15

    q_targets, q_actuals, ee_path, frames = [], [], [], []
    n_steps = int(duration / DT)
    next_render = 0.0

    for step in range(n_steps):
        t = step * DT
        if step % CONTROL_EVERY == 0:
            target = targets_at(t)
            data.ctrl[:] = target
            q_targets.append(target.copy())
            # 到捕获轨迹时再记录，避免开始时抖动
            mujoco.mj_forward(model, data)
            q_actuals.append(data.qpos.copy())
            ee_path.append(data.site("ee").xpos.copy())
        mujoco.mj_step(model, data)
        if t >= next_render:
            renderer.update_scene(data, camera=camera)
            frames.append(renderer.render())
            next_render += 1.0 / FPS

    renderer.close()

    frames_array = np.stack(frames)
    iio.imwrite(OUT / "arm_motion.gif", frames_array, duration=1000 // FPS, loop=0)

    q_targets = np.asarray(q_targets)
    q_actuals = np.asarray(q_actuals)
    ee_path = np.asarray(ee_path)
    q_error = np.sqrt(np.mean((q_targets - q_actuals) ** 2, axis=0))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    t_ctrl = np.arange(len(q_targets)) * CONTROL_EVERY * DT
    for i, joint in enumerate(("joint1", "joint2")):
        axes[0].plot(t_ctrl, q_targets[:, i], "--", label=f"{joint} target")
        axes[0].plot(t_ctrl, q_actuals[:, i], label=f"{joint} actual")
    axes[0].set_xlabel("time (s)")
    axes[0].set_ylabel("angle (rad)")
    axes[0].set_title("joint tracking")
    axes[0].legend()
    axes[1].plot(ee_path[:, 0], ee_path[:, 2], marker="o", markersize=2)
    axes[1].scatter(ee_path[0, 0], ee_path[0, 2], color="tab:green", label="start")
    axes[1].scatter(ee_path[-1, 0], ee_path[-1, 2], color="tab:red", label="end")
    axes[1].set_xlabel("x (m)")
    axes[1].set_ylabel("z (m)")
    axes[1].set_title("end-effector path")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(OUT / "joint_tracking.png", dpi=140)

    print("gif:", OUT / "arm_motion.gif", "frames:", len(frames))
    print("tracking RMSE (rad):", np.round(q_error, 4))


def main() -> None:
    args = parse_args()
    model = mujoco.MjModel.from_xml_path(str(MODEL_PATH))
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)
    mujoco.mj_forward(model, data)
    print("nq:", model.nq, "nu:", model.nu, "home qpos:", data.qpos)
    if args.viewer:
        run_viewer(model, data, args.duration)
    else:
        run_headless(model, data, args.duration)


if __name__ == "__main__":
    main()
