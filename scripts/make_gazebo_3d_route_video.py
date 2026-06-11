import argparse
import math
import os
import xml.etree.ElementTree as ET

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


ROUTE = np.array([
    [-8.8, -8.2],
    [-8.8, -5.6],
    [-8.8, -2.0],
    [-8.7, 1.6],
    [-8.6, 8.5],
    [-5.8, 8.5],
    [-2.0, 7.8],
    [-2.0, 3.0],
    [-1.0, 1.8],
    [2.0, 1.8],
    [2.0, -2.2],
    [2.0, -7.8],
    [5.0, -7.8],
    [8.4, -7.4],
    [8.5, -2.2],
    [8.7, 1.8],
    [8.8, 4.6],
    [8.8, 8.6],
    [6.0, 8.6],
    [2.2, 8.2],
    [2.2, 5.8],
    [8.8, 5.8],
    [8.8, 2.0],
    [2.0, 2.0],
    [-1.5, 2.0],
    [-5.5, 2.0],
    [-8.7, 2.0],
], dtype=float)


def parse_pose(text):
    vals = [0.0] * 6
    if text:
        parts = text.strip().split()
        for i, part in enumerate(parts[:6]):
            vals[i] = float(part)
    return vals


def add_pose(a, b):
    return [a[i] + b[i] for i in range(6)]


def parse_world(world_path):
    root = ET.parse(world_path).getroot()
    world = root.find("world")
    objects = []

    for model in world.findall("model"):
        model_name = model.attrib.get("name", "")
        model_pose = parse_pose(model.findtext("pose"))
        if model_name == "floor":
            continue

        for link in model.findall("link"):
            link_pose = add_pose(model_pose, parse_pose(link.findtext("pose")))
            for visual in link.findall("visual"):
                pose = add_pose(link_pose, parse_pose(visual.findtext("pose")))
                geom = visual.find("geometry")
                if geom is None:
                    continue

                box = geom.find("box")
                cyl = geom.find("cylinder")
                if box is not None:
                    size_text = box.findtext("size", "1 1 1")
                    size = [float(v) for v in size_text.strip().split()[:3]]
                    kind = "wall"
                    if model_name.startswith("crate"):
                        kind = "crate"
                    elif model_name == "start_marker":
                        kind = "marker"
                    objects.append({
                        "kind": kind,
                        "shape": "box",
                        "pose": pose,
                        "size": size,
                        "name": model_name,
                    })
                elif cyl is not None:
                    radius = float(cyl.findtext("radius", "0.5"))
                    length = float(cyl.findtext("length", "1.0"))
                    objects.append({
                        "kind": "pillar",
                        "shape": "cylinder",
                        "pose": pose,
                        "radius": radius,
                        "length": length,
                        "name": model_name,
                    })
    return objects


def box_faces(center, size, yaw):
    cx, cy, cz = center
    sx, sy, sz = size
    x = np.array([-sx / 2, sx / 2])
    y = np.array([-sy / 2, sy / 2])
    z = np.array([-sz / 2, sz / 2])
    corners = np.array([
        [x[0], y[0], z[0]], [x[1], y[0], z[0]], [x[1], y[1], z[0]], [x[0], y[1], z[0]],
        [x[0], y[0], z[1]], [x[1], y[0], z[1]], [x[1], y[1], z[1]], [x[0], y[1], z[1]],
    ])
    rot = np.array([
        [math.cos(yaw), -math.sin(yaw), 0],
        [math.sin(yaw), math.cos(yaw), 0],
        [0, 0, 1],
    ])
    pts = corners @ rot.T + np.array([cx, cy, cz])
    idx = [
        [0, 1, 2, 3],
        [4, 5, 6, 7],
        [0, 1, 5, 4],
        [2, 3, 7, 6],
        [1, 2, 6, 5],
        [0, 3, 7, 4],
    ]
    return [[pts[i] for i in face] for face in idx]


def draw_box(ax, center, size, yaw, face, edge, alpha=1.0, lw=0.4):
    poly = Poly3DCollection(
        box_faces(center, size, yaw),
        facecolors=face,
        edgecolors=edge,
        linewidths=lw,
        alpha=alpha,
    )
    ax.add_collection3d(poly)


def draw_cylinder(ax, center, radius, length, color, alpha=1.0):
    cx, cy, cz = center
    theta = np.linspace(0, 2 * np.pi, 28)
    z = np.linspace(cz - length / 2, cz + length / 2, 2)
    th, zz = np.meshgrid(theta, z)
    xx = cx + radius * np.cos(th)
    yy = cy + radius * np.sin(th)
    ax.plot_surface(xx, yy, zz, color=color, alpha=alpha, linewidth=0, shade=True)


def draw_static_scene(ax, objects):
    draw_box(ax, (0, 0, -0.035), (20, 20, 0.07), 0, "#eceff3", "#c7ccd3", 1.0, 0.2)
    for obj in objects:
        p = obj["pose"]
        if obj["shape"] == "box":
            if obj["kind"] == "wall":
                color, edge, alpha = "#b7bec8", "#7f8792", 0.72
            elif obj["kind"] == "crate":
                color, edge, alpha = "#a77a55", "#6c4a31", 0.95
            else:
                color, edge, alpha = "#3fb56f", "#1c7a45", 0.9
            draw_box(ax, (p[0], p[1], p[2]), obj["size"], p[5], color, edge, alpha, 0.45)
        elif obj["shape"] == "cylinder":
            draw_cylinder(ax, (p[0], p[1], p[2]), obj["radius"], obj["length"], "#777e89", 0.92)


def draw_robot(ax, x, y, yaw):
    z = 0.18
    draw_box(ax, (x, y, z), (0.62, 0.40, 0.16), yaw, "#15191f", "#030405", 1.0, 0.6)
    fwd = np.array([math.cos(yaw), math.sin(yaw), 0])
    left = np.array([-math.sin(yaw), math.cos(yaw), 0])
    top = np.array([x, y, z]) + 0.04 * fwd + np.array([0, 0, 0.11])
    draw_box(ax, top, (0.43, 0.28, 0.07), yaw, "#d6dde2", "#8f9aa3", 1.0, 0.5)

    for sign in [-1, 1]:
        wheel = np.array([x, y, 0.12]) + sign * 0.24 * left
        draw_box(ax, wheel, (0.18, 0.07, 0.21), yaw, "#050506", "#000000", 1.0, 0.4)

    lidar = np.array([x, y, 0.36]) + 0.08 * fwd
    draw_cylinder(ax, lidar, 0.08, 0.08, "#26313a", 1.0)

    nose = np.array([x, y, 0.33]) + 0.46 * fwd
    ax.plot([x, nose[0]], [y, nose[1]], [0.33, nose[2]], color="#2b7fff", linewidth=2.4)

    ray_angles = np.linspace(-0.7, 0.7, 7)
    for a in ray_angles:
        d = np.array([math.cos(yaw + a), math.sin(yaw + a)])
        ax.plot([lidar[0], lidar[0] + 1.5 * d[0]],
                [lidar[1], lidar[1] + 1.5 * d[1]],
                [0.39, 0.39], color="#2b9cff", linewidth=0.7, alpha=0.35)


def setup_axes(ax, title):
    ax.set_xlim(-10.6, 10.6)
    ax.set_ylim(-10.6, 10.6)
    ax.set_zlim(0, 3.2)
    ax.set_box_aspect((1, 1, 0.28))
    ax.view_init(elev=38, azim=-48)
    ax.set_xlabel("X, m", labelpad=5)
    ax.set_ylabel("Y, m", labelpad=5)
    ax.set_zlabel("Z, m", labelpad=5)
    ax.set_title(title, fontsize=15, pad=12)
    ax.grid(True, alpha=0.25)


def load_trajectory(path, start_x, start_y):
    df = pd.read_csv(path)
    x = start_x + df["x_m"].to_numpy(dtype=float)
    y = start_y + df["y_m"].to_numpy(dtype=float)
    yaw = df["yaw_rad"].to_numpy(dtype=float)
    t = df["t_sec"].to_numpy(dtype=float)
    return t, x, y, yaw


def render_video(world_path, trajectory_csv, out_path, start_x, start_y, seconds, fps):
    objects = parse_world(world_path)
    t, x, y, yaw = load_trajectory(trajectory_csv, start_x, start_y)
    frame_count = int(seconds * fps)
    idxs = np.linspace(0, len(x) - 1, frame_count).astype(int)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    width, height = 1280, 720
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Could not open video writer: {out_path}")

    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)

    for n, idx in enumerate(idxs):
        fig.clf()
        ax = fig.add_subplot(111, projection="3d")
        setup_axes(ax, "3D Gazebo route playback")
        draw_static_scene(ax, objects)

        ax.plot(ROUTE[:, 0], ROUTE[:, 1], np.full(len(ROUTE), 0.08),
                color="#d21f2b", linewidth=2.2, linestyle="--", alpha=0.75)

        step = max(1, idx // 1200)
        trail_slice = slice(0, idx + 1, step)
        ax.plot(x[trail_slice], y[trail_slice], np.full(len(x[trail_slice]), 0.13),
                color="#0066cc", linewidth=2.8, alpha=0.95)

        draw_robot(ax, x[idx], y[idx], yaw[idx])

        ax.text2D(0.02, 0.94, f"t = {t[idx] - t[0]:.1f} s", transform=ax.transAxes, fontsize=12)
        ax.text2D(0.02, 0.89, "red dashed: planned route", transform=ax.transAxes, fontsize=10, color="#b91c1c")
        ax.text2D(0.02, 0.85, "blue: robot trajectory", transform=ax.transAxes, fontsize=10, color="#005eb8")

        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frame = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGR)
        writer.write(frame)

        if n % 60 == 0:
            print(f"frame {n + 1}/{frame_count}")

    writer.release()
    plt.close(fig)
    print(out_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", default=r"D:\lidar\ros2_ws\src\lidar_slam_robot\worlds\slam_room.sdf")
    parser.add_argument("--trajectory", default=r"D:\lidar\results\trajectory\wsl_loc30hz_run1_double_divergence_trajectory.csv")
    parser.add_argument("--out", default=r"D:\lidar\results\videos\gazebo_3d_route_playback.mp4")
    parser.add_argument("--start-x", type=float, default=-8.2)
    parser.add_argument("--start-y", type=float, default=-8.2)
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()

    render_video(args.world, args.trajectory, args.out, args.start_x, args.start_y, args.seconds, args.fps)


if __name__ == "__main__":
    main()
