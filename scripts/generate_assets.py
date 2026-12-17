#!/usr/bin/env python3
"""
HYPERCORE OS // 3D Animated SVG Asset Generator for emkax GitHub Profile
Zero external dependencies (Python 3.12 standard library only).
Generates 100% GitHub-compatible animated SVGs (SMIL + CSS keyframes, no <script> or <foreignObject>).
"""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

# ==============================================================================
# PROFILE CONFIGURATION (Edit & re-run `python scripts/generate_assets.py`)
# ==============================================================================

PROFILE_CONFIG = {
    "handle": "emkax",
    "display_name": "EMKAX",
    "os_label": "HYPERCORE OS v4.2 // KERNEL ACTIVE // NODE: EMKAX",
    "role_line": "SYSTEMS ENGINEERING  •  GPU / AI COMPUTE  •  CLOUD & KUBERNETES  •  HARDWARE",
    "terminal_prompt": "emkax@hypercore:~$ ./neofetch --overclock --telemetry",
    "about": {
        "OPERATOR": "emkax",
        "ARCHITECTURE": "C / C++ / Rust  •  NVIDIA CUDA  •  Bash",
        "NEURAL_ENGINES": "PyTorch  •  TensorFlow  •  Keras  •  OpenCV  •  SciPy Stack",
        "CLOUD_MESH": "AWS  •  Azure  •  GCP  •  Cloudflare  •  Kubernetes  •  Cisco",
        "EDGE_&_WEB": "Node.js  •  JavaScript  •  Web3.js  •  Arduino",
        "LEARNING_NOW": "GPU Kernel Optimization  •  Distributed Systems  •  Rust Async",
    },
    "tech_clusters": [
        {
            "id": "01",
            "title": "01 // SYSTEMS & HARDWARE",
            "accent": "#00f5ff",
            "accent_dark": "#063b47",
            "items": ["C++", "C", "Rust", "CUDA (NVIDIA)", "Arduino", "Bash Script"],
        },
        {
            "id": "02",
            "title": "02 // AI, ML & DATA SCIENCE",
            "accent": "#bb9af7",
            "accent_dark": "#2d1e4f",
            "items": [
                "Python",
                "PyTorch",
                "TensorFlow",
                "Keras",
                "OpenCV",
                "NumPy",
                "SciPy",
                "Pandas",
                "Matplotlib",
                "scikit-learn",
            ],
        },
        {
            "id": "03",
            "title": "03 // CLOUD, K8S & NETWORKING",
            "accent": "#ff9e64",
            "accent_dark": "#472711",
            "items": ["AWS", "Azure", "Google Cloud", "Cloudflare", "Kubernetes", "Cisco"],
        },
        {
            "id": "04",
            "title": "04 // WEB, RUNTIME & TOOLING",
            "accent": "#73daca",
            "accent_dark": "#103b35",
            "items": [
                "JavaScript",
                "Node.js",
                "Nodemon",
                "NPM",
                "Web3.js",
                "Git",
                "GitHub",
                "Postman",
            ],
        },
    ],
    "socials": {
        "instagram": "https://instagram.com/mmmkaa57",
        "x": "https://x.com/emkax47",
        "buymeacoffee": "https://buymeacoffee.com/emkax",
    },
    "footer_text": "EMKAX  //  ENGINEERED WITH PRECISION  •  BUILT FOR SCALE",
}

PALETTE = {
    "void": "#070b14",
    "obsidian": "#0d1117",
    "surface": "#0f1624",
    "border": "#1f2b40",
    "cyan": "#00f5ff",
    "violet": "#bb9af7",
    "deep_violet": "#9d4edd",
    "magenta": "#ff2a85",
    "mint": "#73daca",
    "lime": "#39ff14",
    "amber": "#ff9e64",
    "text": "#e6edf3",
    "muted": "#8b949e",
}

MONO_FONT = "'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS_FONT = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"


# ==============================================================================
# 3D VECTOR MATH & SMIL ANIMATION HELPERS
# ==============================================================================

Vec3 = tuple[float, float, float]
Vec2 = tuple[float, float]


def rot_x(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x, y * ca - z * sa, y * sa + z * ca)


def rot_y(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x * ca + z * sa, y, -x * sa + z * ca)


def rot_z(v: Vec3, a: float) -> Vec3:
    x, y, z = v
    ca, sa = math.cos(a), math.sin(a)
    return (x * ca - y * sa, x * sa + y * ca, z)


def rotate_euler(v: Vec3, ax: float, ay: float, az: float) -> Vec3:
    return rot_z(rot_y(rot_x(v, ax), ay), az)


def sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm3(v: Vec3) -> Vec3:
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if length < 1e-9:
        return (0.0, 0.0, 1.0)
    return (v[0] / length, v[1] / length, v[2] / length)


def project(v: Vec3, cx: float, cy: float, fov: float, dist: float) -> tuple[float, float, float]:
    """Perspective projection returning (screen_x, screen_y, z_depth)."""
    denom = max(0.25, dist - v[2])
    factor = fov / denom
    return (cx + v[0] * factor, cy - v[1] * factor, v[2])


def iso(x: float, y: float, z: float, cx: float, cy: float, scale: float = 1.0) -> Vec2:
    """Isometric 2:1 projection where +x goes right-down, +y goes left-down, +z goes up."""
    sx = cx + (x - y) * 0.8660254 * scale
    sy = cy + (x + y) * 0.5 * scale - z * scale
    return (sx, sy)


def fmt_pts(pts: list[Vec2]) -> str:
    return " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts)


def smil_values(seq: list[str], seamless: bool = True) -> str:
    if seamless and seq and seq[-1] != seq[0]:
        seq = [*seq, seq[0]]
    return ";".join(seq)


def smil_anim(
    attr: str,
    seq: list[str],
    dur: str,
    begin: str = "0s",
    seamless: bool = True,
    calc_mode: str = "linear",
) -> str:
    vals = smil_values(seq, seamless=seamless)
    cm = f' calcMode="{calc_mode}"' if calc_mode != "linear" else ""
    return f'<animate attributeName="{attr}" values="{vals}" dur="{dur}" begin="{begin}" repeatCount="indefinite"{cm}/>'


def hud_corners(x: float, y: float, w: float, h: float, size: float = 16, color: str = "#00f5ff", sw: float = 2.0) -> str:
    x2, y2 = x + w, y + h
    paths = [
        f"M {x:.1f} {y + size:.1f} L {x:.1f} {y:.1f} L {x + size:.1f} {y:.1f}",
        f"M {x2 - size:.1f} {y:.1f} L {x2:.1f} {y:.1f} L {x2:.1f} {y + size:.1f}",
        f"M {x:.1f} {y2 - size:.1f} L {x:.1f} {y2:.1f} L {x + size:.1f} {y2:.1f}",
        f"M {x2 - size:.1f} {y2:.1f} L {x2:.1f} {y2:.1f} L {x2:.1f} {y2 - size:.1f}",
    ]
    return "\n".join(
        f'<path d="{p}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="square" opacity="0.9"/>'
        for p in paths
    )


def build_icosahedron(radius: float = 1.0) -> tuple[list[Vec3], list[tuple[int, int, int]], list[tuple[int, int]]]:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    for vx, vy, vz in raw:
        nx, ny, nz = norm3((float(vx), float(vy), float(vz)))
        verts.append((nx * radius, ny * radius, nz * radius))

    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    edge_set: set[tuple[int, int]] = set()
    for a, b, c in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            edge_set.add((min(u, v), max(u, v)))
    return verts, faces, sorted(edge_set)


def build_octahedron(radius: float = 1.0) -> tuple[list[Vec3], list[tuple[int, int, int]], list[tuple[int, int]]]:
    verts = [
        (radius, 0.0, 0.0),
        (-radius, 0.0, 0.0),
        (0.0, radius, 0.0),
        (0.0, -radius, 0.0),
        (0.0, 0.0, radius),
        (0.0, 0.0, -radius),
    ]
    faces = [
        (4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0),
        (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3),
    ]
    edge_set: set[tuple[int, int]] = set()
    for a, b, c in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            edge_set.add((min(u, v), max(u, v)))
    return verts, faces, sorted(edge_set)


# ==============================================================================
# ASSET 1: hero-3d-hypercore.svg (1200 x 440)
# ==============================================================================

def generate_hero_svg() -> str:
    W, H = 1200, 440
    frames = 36
    dur = "12s"
    cx, cy = 905.0, 212.0
    fov, dist = 420.0, 4.4

    # 1. Receding 3D cyber-grid floor
    grid_lines_svg: list[str] = []
    horizon_y = 268.0
    floor_bottom = 428.0
    vp_x = 700.0
    for i in range(-12, 13):
        bx = vp_x + i * 95.0
        tx = vp_x + i * 16.0
        opacity = max(0.08, 0.36 - abs(i) * 0.022)
        grid_lines_svg.append(
            f'<line x1="{tx:.1f}" y1="{horizon_y:.1f}" x2="{bx:.1f}" y2="{floor_bottom:.1f}" '
            f'stroke="#00f5ff" stroke-width="1" stroke-opacity="{opacity:.2f}"/>'
        )

    # Animated horizontal receding depth bars (perspective Z spacing)
    num_hbars = 10
    h_frames = 20
    for b in range(num_hbars):
        ys: list[str] = []
        ops: list[str] = []
        for f in range(h_frames):
            t = ((b + f / h_frames) % num_hbars) / num_hbars
            # Exponential perspective depth mapping
            depth_t = t ** 2.1
            yy = horizon_y + depth_t * (floor_bottom - horizon_y)
            op = 0.04 + 0.36 * depth_t
            ys.append(f"{yy:.1f}")
            ops.append(f"{op:.2f}")
        grid_lines_svg.append(
            f'<line x1="12" y1="{ys[0]}" x2="{W - 12}" y2="{ys[0]}" stroke="#bb9af7" stroke-width="1.1">'
            f'{smil_anim("y1", ys, "3.2s")}{smil_anim("y2", ys, "3.2s")}{smil_anim("stroke-opacity", ops, "3.2s")}'
            f"</line>"
        )

    # 2. Outer 3D Rotating Icosahedron
    ico_verts, ico_faces, ico_edges = build_icosahedron(radius=1.22)
    ico_face_polys: list[str] = []
    ico_edge_lines: list[str] = []
    ico_node_circles: list[str] = []

    ico_proj_frames: list[list[tuple[float, float, float]]] = []
    ico_rot_frames: list[list[Vec3]] = []
    for f in range(frames):
        ang = 2.0 * math.pi * f / frames
        r_verts = [rotate_euler(v, 0.38 + ang, ang * 2.0, 0.22 * math.sin(ang)) for v in ico_verts]
        ico_rot_frames.append(r_verts)
        ico_proj_frames.append([project(v, cx, cy, fov, dist) for v in r_verts])

    for idx, (a, b, c) in enumerate(ico_faces):
        pts_seq: list[str] = []
        op_seq: list[str] = []
        for f in range(frames):
            rv = ico_rot_frames[f]
            pv = ico_proj_frames[f]
            n = norm3(cross3(sub3(rv[b], rv[a]), sub3(rv[c], rv[a])))
            # Facing camera (+z)
            nz = max(0.0, n[2])
            fill_op = 0.0 if nz <= 0.02 else 0.05 + 0.20 * (nz ** 1.3)
            pts_seq.append(fmt_pts([(pv[a][0], pv[a][1]), (pv[b][0], pv[b][1]), (pv[c][0], pv[c][1])]))
            op_seq.append(f"{fill_op:.3f}")
        fill_col = "#00f5ff" if idx % 2 == 0 else "#9d4edd"
        ico_face_polys.append(
            f'<polygon points="{pts_seq[0]}" fill="{fill_col}" fill-opacity="{op_seq[0]}" stroke="none">'
            f'{smil_anim("points", pts_seq, dur)}{smil_anim("fill-opacity", op_seq, dur)}'
            f"</polygon>"
        )

    for u, v in ico_edges:
        x1s, y1s, x2s, y2s, ops, sws = [], [], [], [], [], []
        for f in range(frames):
            pv = ico_proj_frames[f]
            z_avg = 0.5 * (pv[u][2] + pv[v][2])
            depth_norm = max(0.0, min(1.0, (z_avg + 1.25) / 2.5))
            x1s.append(f"{pv[u][0]:.1f}")
            y1s.append(f"{pv[u][1]:.1f}")
            x2s.append(f"{pv[v][0]:.1f}")
            y2s.append(f"{pv[v][1]:.1f}")
            ops.append(f"{0.18 + 0.72 * depth_norm:.2f}")
            sws.append(f"{0.8 + 1.3 * depth_norm:.2f}")
        ico_edge_lines.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" stroke="#00f5ff" stroke-linecap="round">'
            f'{smil_anim("x1", x1s, dur)}{smil_anim("y1", y1s, dur)}'
            f'{smil_anim("x2", x2s, dur)}{smil_anim("y2", y2s, dur)}'
            f'{smil_anim("stroke-opacity", ops, dur)}{smil_anim("stroke-width", sws, dur)}'
            f"</line>"
        )

    for vi in range(len(ico_verts)):
        cxs, cys, rs, ops = [], [], [], []
        for f in range(frames):
            px, py, pz = ico_proj_frames[f][vi]
            dn = max(0.0, min(1.0, (pz + 1.25) / 2.5))
            cxs.append(f"{px:.1f}")
            cys.append(f"{py:.1f}")
            rs.append(f"{1.6 + 2.4 * dn:.1f}")
            ops.append(f"{0.25 + 0.75 * dn:.2f}")
        ico_node_circles.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rs[0]}" fill="#e6edf3" fill-opacity="{ops[0]}">'
            f'{smil_anim("cx", cxs, dur)}{smil_anim("cy", cys, dur)}'
            f'{smil_anim("r", rs, dur)}{smil_anim("fill-opacity", ops, dur)}'
            f"</circle>"
        )

    # 3. Inner Counter-Rotating 3D Octahedron Plasma Core
    oct_verts, oct_faces, oct_edges = build_octahedron(radius=0.58)
    oct_proj_frames: list[list[tuple[float, float, float]]] = []
    oct_rot_frames: list[list[Vec3]] = []
    for f in range(frames):
        ang = -2.0 * math.pi * f / frames
        rv = [rotate_euler(v, ang * 2.0 + 0.4, ang * 3.0, ang) for v in oct_verts]
        oct_rot_frames.append(rv)
        oct_proj_frames.append([project(v, cx, cy, fov, dist) for v in rv])

    oct_polys: list[str] = []
    for idx, (a, b, c) in enumerate(oct_faces):
        pts_seq, op_seq = [], []
        for f in range(frames):
            rv = oct_rot_frames[f]
            pv = oct_proj_frames[f]
            n = norm3(cross3(sub3(rv[b], rv[a]), sub3(rv[c], rv[a])))
            nz = max(0.0, n[2])
            fill_op = 0.04 if nz <= 0.02 else 0.14 + 0.34 * nz
            pts_seq.append(fmt_pts([(pv[a][0], pv[a][1]), (pv[b][0], pv[b][1]), (pv[c][0], pv[c][1])]))
            op_seq.append(f"{fill_op:.3f}")
        col = "#ff2a85" if idx % 2 == 0 else "#bb9af7"
        oct_polys.append(
            f'<polygon points="{pts_seq[0]}" fill="{col}" fill-opacity="{op_seq[0]}" '
            f'stroke="#ff2a85" stroke-width="1.2" stroke-opacity="0.85">'
            f'{smil_anim("points", pts_seq, dur)}{smil_anim("fill-opacity", op_seq, dur)}'
            f"</polygon>"
        )

    # 4. Two Tilted 3D Orbital Gyroscope Rings + 3 Orbiting Satellite Nodes
    ring_segs = 36
    ring_specs = [
        {"r": 1.62, "tilt_x": 1.12, "tilt_z": 0.42, "color": "#00f5ff", "speed": 1},
        {"r": 1.82, "tilt_x": -0.92, "tilt_z": -0.48, "color": "#bb9af7", "speed": -1},
    ]
    rings_svg: list[str] = []
    for r_idx, spec in enumerate(ring_specs):
        pts_static: list[Vec2] = []
        for s in range(ring_segs):
            th = 2.0 * math.pi * s / ring_segs
            p3 = (spec["r"] * math.cos(th), spec["r"] * math.sin(th), 0.0)
            p3 = rotate_euler(p3, spec["tilt_x"], 0.18, spec["tilt_z"])
            px, py, _ = project(p3, cx, cy, fov, dist)
            pts_static.append((px, py))
        d_path = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts_static) + " Z"
        rings_svg.append(
            f'<path d="{d_path}" fill="none" stroke="{spec["color"]}" stroke-width="1.3" '
            f'stroke-dasharray="8 6" stroke-opacity="0.55">'
            f'<animate attributeName="stroke-dashoffset" values="0;{28 * spec["speed"]}" dur="2.5s" repeatCount="indefinite"/>'
            f"</path>"
        )

    satellites = [
        {"label": "CUDA", "color": "#39ff14", "r": 1.62, "tilt_x": 1.12, "tilt_z": 0.42, "phase": 0.0, "dir": 1},
        {"label": "RUST", "color": "#ff9e64", "r": 1.62, "tilt_x": 1.12, "tilt_z": 0.42, "phase": math.pi, "dir": 1},
        {"label": "AI", "color": "#ff2a85", "r": 1.82, "tilt_x": -0.92, "tilt_z": -0.48, "phase": 1.1, "dir": -1},
    ]
    sats_svg: list[str] = []
    for sat in satellites:
        cxs, cys, lxs, lys, ops = [], [], [], [], []
        for f in range(frames):
            th = sat["phase"] + sat["dir"] * (2.0 * math.pi * f / frames)
            p3 = (sat["r"] * math.cos(th), sat["r"] * math.sin(th), 0.0)
            p3 = rotate_euler(p3, sat["tilt_x"], 0.18, sat["tilt_z"])
            px, py, pz = project(p3, cx, cy, fov, dist)
            dn = max(0.0, min(1.0, (pz + 1.8) / 3.6))
            cxs.append(f"{px:.1f}")
            cys.append(f"{py:.1f}")
            lxs.append(f"{px + 9:.1f}")
            lys.append(f"{py + 3:.1f}")
            ops.append(f"{0.30 + 0.70 * dn:.2f}")
        sats_svg.append(
            f'<g>'
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="5.2" fill="{sat["color"]}" fill-opacity="{ops[0]}" filter="url(#heroGlow)">'
            f'{smil_anim("cx", cxs, dur)}{smil_anim("cy", cys, dur)}{smil_anim("fill-opacity", ops, dur)}'
            f'</circle>'
            f'<text x="{lxs[0]}" y="{lys[0]}" fill="{sat["color"]}" font-family="{MONO_FONT}" font-size="10" font-weight="700" opacity="{ops[0]}">'
            f'{escape(sat["label"])}'
            f'{smil_anim("x", lxs, dur)}{smil_anim("y", lys, dur)}{smil_anim("opacity", ops, dur)}'
            f'</text>'
            f'</g>'
        )

    # 5. Twinkling Starfield Particles
    stars = [
        (68, 52, 1.4, "#00f5ff", "3.1s", "0s"),
        (142, 92, 1.1, "#bb9af7", "4.2s", "0.7s"),
        (285, 44, 1.6, "#e6edf3", "2.8s", "1.1s"),
        (412, 74, 1.2, "#00f5ff", "3.6s", "0.4s"),
        (534, 48, 1.5, "#ff2a85", "4.0s", "1.5s"),
        (648, 86, 1.1, "#73daca", "3.3s", "0.9s"),
        (740, 46, 1.4, "#bb9af7", "2.9s", "1.8s"),
        (1118, 64, 1.5, "#00f5ff", "3.5s", "0.3s"),
        (1148, 138, 1.2, "#ff2a85", "4.4s", "1.2s"),
        (1072, 342, 1.4, "#73daca", "3.7s", "0.6s"),
        (688, 336, 1.2, "#00f5ff", "3.0s", "1.4s"),
    ]
    stars_svg = "\n".join(
        f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{sc}">'
        f'<animate attributeName="opacity" values="0.15;0.95;0.15" dur="{sd}" begin="{sb}" repeatCount="indefinite"/>'
        f"</circle>"
        for sx, sy, sr, sc, sd, sb in stars
    )

    # 6. Animated Equalizer / Telemetry Bars (Bottom Left HUD)
    eq_bars: list[str] = []
    for i in range(18):
        bx = 56 + i * 11
        base_h = 8 + ((i * 7) % 14)
        peak_h = 18 + ((i * 11) % 20)
        by1 = 382 - base_h
        by2 = 382 - peak_h
        col = "#00f5ff" if i < 10 else ("#bb9af7" if i < 15 else "#ff2a85")
        bdur = f"{1.1 + (i % 5) * 0.25:.2f}s"
        eq_bars.append(
            f'<rect x="{bx}" y="{by1}" width="6" height="{base_h}" rx="1.5" fill="{col}" opacity="0.88">'
            f'<animate attributeName="height" values="{base_h};{peak_h};{base_h}" dur="{bdur}" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{by1};{by2};{by1}" dur="{bdur}" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX 3D Hypercore Hero Banner">
  <defs>
    <linearGradient id="heroBgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060913"/>
      <stop offset="55%" stop-color="#0c1222"/>
      <stop offset="100%" stop-color="#110c24"/>
    </linearGradient>
    <radialGradient id="heroCoreAura" cx="75%" cy="48%" r="42%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.22"/>
      <stop offset="45%" stop-color="#9d4edd" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#070b14" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="heroTitleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="38%" stop-color="#00f5ff"/>
      <stop offset="75%" stop-color="#bb9af7"/>
      <stop offset="100%" stop-color="#ff2a85"/>
    </linearGradient>
    <linearGradient id="heroSheenGrad" x1="-30%" y1="0%" x2="130%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="46%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.65"/>
      <stop offset="54%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
      <animate attributeName="x1" values="-120%;120%" dur="4.5s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0%;240%" dur="4.5s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="heroBorderGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#bb9af7"/>
      <stop offset="100%" stop-color="#ff2a85"/>
    </linearGradient>
    <pattern id="heroScanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#00f5ff" fill-opacity="0.03"/>
    </pattern>
    <filter id="heroGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="heroFrameClip">
      <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18"/>
    </clipPath>
  </defs>

  <!-- Outer Shell -->
  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#heroBgGrad)" stroke="url(#heroBorderGrad)" stroke-width="1.6"/>

  <g clip-path="url(#heroFrameClip)">
    <!-- Core Aura & Scanlines -->
    <rect x="8" y="8" width="{W - 16}" height="{H - 16}" fill="url(#heroCoreAura)"/>
    <rect x="8" y="8" width="{W - 16}" height="{H - 16}" fill="url(#heroScanlines)"/>

    <!-- 3D Receding Perspective Cyber Grid Floor -->
    <g>{"".join(grid_lines_svg)}</g>
    <line x1="12" y1="{horizon_y:.1f}" x2="{W - 12}" y2="{horizon_y:.1f}" stroke="#00f5ff" stroke-width="1.2" stroke-opacity="0.45"/>

    <!-- Starfield -->
    {stars_svg}

    <!-- HUD Corner Brackets -->
    {hud_corners(24, 24, W - 48, H - 48, size=22, color="#00f5ff", sw=2.0)}

    <!-- Top Live Status Pill -->
    <g transform="translate(56, 48)">
      <rect x="0" y="0" width="438" height="28" rx="14" fill="#0d1526" stroke="#1f2b40" stroke-width="1.2"/>
      <circle cx="18" cy="14" r="4.5" fill="#39ff14">
        <animate attributeName="opacity" values="1;0.25;1" dur="1.4s" repeatCount="indefinite"/>
      </circle>
      <circle cx="18" cy="14" r="9" fill="#39ff14" fill-opacity="0.18">
        <animate attributeName="r" values="5;11;5" dur="1.4s" repeatCount="indefinite"/>
        <animate attributeName="fill-opacity" values="0.35;0;0.35" dur="1.4s" repeatCount="indefinite"/>
      </circle>
      <text x="34" y="18" fill="#73daca" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.1">{escape(PROFILE_CONFIG["os_label"])}</text>
    </g>

    <!-- Chromatic Glitch Hero Typography -->
    <g transform="translate(56, 178)">
      <text x="0" y="0" fill="#ff2a85" font-family="{SANS_FONT}" font-size="96" font-weight="900" letter-spacing="10" opacity="0.42">
        {escape(PROFILE_CONFIG["display_name"])}
        <animate attributeName="x" values="3;5;2;3" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="y" values="-2;-1;-3;-2" dur="4.2s" repeatCount="indefinite"/>
      </text>
      <text x="0" y="0" fill="#00f5ff" font-family="{SANS_FONT}" font-size="96" font-weight="900" letter-spacing="10" opacity="0.42">
        {escape(PROFILE_CONFIG["display_name"])}
        <animate attributeName="x" values="-3;-5;-2;-3" dur="3.8s" repeatCount="indefinite"/>
        <animate attributeName="y" values="2;1;3;2" dur="3.8s" repeatCount="indefinite"/>
      </text>
      <text x="0" y="0" fill="url(#heroTitleGrad)" font-family="{SANS_FONT}" font-size="96" font-weight="900" letter-spacing="10" filter="url(#heroGlow)">
        {escape(PROFILE_CONFIG["display_name"])}
      </text>
      <text x="0" y="0" fill="url(#heroSheenGrad)" font-family="{SANS_FONT}" font-size="96" font-weight="900" letter-spacing="10">
        {escape(PROFILE_CONFIG["display_name"])}
      </text>
    </g>

    <!-- Role Telemetry Subtitle -->
    <text x="58" y="218" fill="#e6edf3" font-family="{MONO_FONT}" font-size="13.5" font-weight="600" letter-spacing="1.4" opacity="0.92">
      {escape(PROFILE_CONFIG["role_line"])}
    </text>

    <!-- Sci-Fi Boot Bar -->
    <g transform="translate(58, 240)">
      <rect x="0" y="0" width="540" height="32" rx="6" fill="#09101d" stroke="#1f2b40" stroke-width="1.2"/>
      <text x="14" y="20" fill="#00f5ff" font-family="{MONO_FONT}" font-size="12" font-weight="600">
        &gt; NEURAL_COMPUTE :: CUDA + RUST + PYTORCH + K8S // READY
      </text>
      <rect x="514" y="9" width="8" height="14" fill="#00f5ff">
        <animate attributeName="opacity" values="1;0;1" dur="0.9s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Bottom-Left Equalizer & Spec Strip -->
    <g>
      {"".join(eq_bars)}
      <text x="266" y="366" fill="#8b949e" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="1">TELEMETRY STREAM // 60FPS VECTOR ENGINE</text>
      <text x="266" y="382" fill="#bb9af7" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="1">30 INTEGRATED STACK MODULES ONLINE</text>
    </g>

    <!-- Right-Center 3D Holographic Core -->
    <g>
      <!-- Outer Reticle Rings -->
      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="168" fill="none" stroke="#1f2b40" stroke-width="1.2" stroke-dasharray="4 6"/>
      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="154" fill="none" stroke="#00f5ff" stroke-width="1" stroke-opacity="0.28"/>

      <!-- 3D Orbital Gyroscope Rings -->
      {"".join(rings_svg)}

      <!-- Inner Counter-Rotating 3D Octahedron -->
      {"".join(oct_polys)}

      <!-- Outer Rotating 3D Icosahedron -->
      {"".join(ico_face_polys)}
      {"".join(ico_edge_lines)}
      {"".join(ico_node_circles)}

      <!-- 3D Orbiting Satellite Nodes -->
      {"".join(sats_svg)}

      <!-- Core Label -->
      <text x="{cx:.1f}" y="406" text-anchor="middle" fill="#8b949e" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="2">
        HYPERCORE // 3D ICOSAHEDRAL REACTOR
      </text>
    </g>
  </g>
</svg>'''


# ==============================================================================
# ASSET 2: divider-pulse.svg (1200 x 48)
# ==============================================================================

def generate_divider_svg() -> str:
    W, H = 1200, 48
    cy = H / 2.0
    left_trace = f"M 24 {cy:.1f} L 220 {cy:.1f} L 240 {cy - 9:.1f} L 420 {cy - 9:.1f} L 440 {cy:.1f} L 570 {cy:.1f}"
    right_trace = f"M 1176 {cy:.1f} L 980 {cy:.1f} L 960 {cy - 9:.1f} L 780 {cy - 9:.1f} L 760 {cy:.1f} L 630 {cy:.1f}"
    left_sub = f"M 80 {cy + 10:.1f} L 340 {cy + 10:.1f} L 356 {cy:.1f}"
    right_sub = f"M 1120 {cy + 10:.1f} L 860 {cy + 10:.1f} L 844 {cy:.1f}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Animated Cyber Signal Bus Divider">
  <defs>
    <filter id="divGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <path id="divLeftPath" d="{left_trace}"/>
    <path id="divRightPath" d="{right_trace}"/>
  </defs>

  <!-- Base PCB Traces -->
  <path d="{left_trace}" fill="none" stroke="#1f2b40" stroke-width="2"/>
  <path d="{right_trace}" fill="none" stroke="#1f2b40" stroke-width="2"/>
  <path d="{left_sub}" fill="none" stroke="#1f2b40" stroke-width="1.2"/>
  <path d="{right_sub}" fill="none" stroke="#1f2b40" stroke-width="1.2"/>

  <!-- Subtle Glow Overlay -->
  <path d="{left_trace}" fill="none" stroke="#00f5ff" stroke-width="1" stroke-opacity="0.35"/>
  <path d="{right_trace}" fill="none" stroke="#ff2a85" stroke-width="1" stroke-opacity="0.35"/>

  <!-- PCB Via Nodes -->
  <circle cx="24" cy="{cy:.1f}" r="3" fill="#00f5ff" opacity="0.7"/>
  <circle cx="1176" cy="{cy:.1f}" r="3" fill="#ff2a85" opacity="0.7"/>
  <circle cx="80" cy="{cy + 10:.1f}" r="2.2" fill="#bb9af7" opacity="0.6"/>
  <circle cx="1120" cy="{cy + 10:.1f}" r="2.2" fill="#bb9af7" opacity="0.6"/>

  <!-- Animated Light Packets Traveling Toward Core -->
  <circle r="3.8" fill="#00f5ff" filter="url(#divGlow)">
    <animateMotion dur="2.6s" repeatCount="indefinite">
      <mpath href="#divLeftPath"/>
    </animateMotion>
    <animate attributeName="opacity" values="0;1;1;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>
  <circle r="3.8" fill="#ff2a85" filter="url(#divGlow)">
    <animateMotion dur="2.6s" repeatCount="indefinite">
      <mpath href="#divRightPath"/>
    </animateMotion>
    <animate attributeName="opacity" values="0;1;1;0" dur="2.6s" repeatCount="indefinite"/>
  </circle>

  <!-- Central Pulsing Hexagonal Prism -->
  <g transform="translate(600, {cy:.1f})">
    <polygon points="0,-16 14,-8 14,8 0,16 -14,8 -14,-8" fill="#0f1624" stroke="#bb9af7" stroke-width="1.6" filter="url(#divGlow)">
      <animate attributeName="stroke" values="#00f5ff;#bb9af7;#ff2a85;#00f5ff" dur="4s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="0,-8 7,-4 7,4 0,8 -7,4 -7,-4" fill="#00f5ff" fill-opacity="0.75">
      <animate attributeName="fill-opacity" values="0.35;0.95;0.35" dur="2s" repeatCount="indefinite"/>
    </polygon>
  </g>
</svg>'''


# ==============================================================================
# ASSET 3: about-terminal.svg (1200 x 350)
# ==============================================================================

def generate_about_terminal_svg() -> str:
    W, H = 1200, 350
    # Right Pane: 3D Torus Knot Neural Lattice
    cx, cy = 974.0, 178.0
    fov, dist = 330.0, 4.3
    frames = 40
    dur = "10s"
    n_pts = 56

    # (p=2, q=3) trefoil torus knot
    base_knot: list[Vec3] = []
    for i in range(n_pts):
        t = 2.0 * math.pi * i / n_pts
        r = 0.82 + 0.34 * math.cos(3.0 * t)
        x = r * math.cos(2.0 * t)
        y = r * math.sin(2.0 * t)
        z = 0.42 * math.sin(3.0 * t)
        base_knot.append((x, y, z))

    knot_frames: list[list[tuple[float, float, float]]] = []
    for f in range(frames):
        ang = 2.0 * math.pi * f / frames
        frame_pts: list[tuple[float, float, float]] = []
        for v in base_knot:
            rv = rotate_euler(v, 0.55 + ang, ang * 1.0, 0.3 * math.sin(ang))
            frame_pts.append(project(rv, cx, cy, fov, dist))
        knot_frames.append(frame_pts)

    knot_segments: list[str] = []
    for i in range(n_pts):
        j = (i + 1) % n_pts
        x1s, y1s, x2s, y2s, ops = [], [], [], [], []
        for f in range(frames):
            p1 = knot_frames[f][i]
            p2 = knot_frames[f][j]
            z_avg = 0.5 * (p1[2] + p2[2])
            dn = max(0.0, min(1.0, (z_avg + 1.15) / 2.3))
            x1s.append(f"{p1[0]:.1f}")
            y1s.append(f"{p1[1]:.1f}")
            x2s.append(f"{p2[0]:.1f}")
            y2s.append(f"{p2[1]:.1f}")
            ops.append(f"{0.22 + 0.78 * dn:.2f}")
        col = "#00f5ff" if i % 3 == 0 else ("#bb9af7" if i % 3 == 1 else "#ff2a85")
        knot_segments.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" '
            f'stroke="{col}" stroke-width="2.4" stroke-linecap="round" stroke-opacity="{ops[0]}">'
            f'{smil_anim("x1", x1s, dur)}{smil_anim("y1", y1s, dur)}'
            f'{smil_anim("x2", x2s, dur)}{smil_anim("y2", y2s, dur)}'
            f'{smil_anim("stroke-opacity", ops, dur)}'
            f"</line>"
        )

    # Neural Lattice Node Dots (every 4th point)
    knot_nodes: list[str] = []
    for i in range(0, n_pts, 4):
        cxs, cys, rs = [], [], []
        for f in range(frames):
            px, py, pz = knot_frames[f][i]
            dn = max(0.0, min(1.0, (pz + 1.15) / 2.3))
            cxs.append(f"{px:.1f}")
            cys.append(f"{py:.1f}")
            rs.append(f"{2.2 + 2.4 * dn:.1f}")
        knot_nodes.append(
            f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rs[0]}" fill="#e6edf3">'
            f'{smil_anim("cx", cxs, dur)}{smil_anim("cy", cys, dur)}{smil_anim("r", rs, dur)}'
            f"</circle>"
        )

    # Left Pane Telemetry Rows
    about_rows = list(PROFILE_CONFIG["about"].items())
    row_colors = ["#00f5ff", "#73daca", "#bb9af7", "#ff9e64", "#00f5ff", "#ff2a85"]
    rows_svg: list[str] = []
    for idx, (key, val) in enumerate(about_rows):
        ry = 112 + idx * 28
        col = row_colors[idx % len(row_colors)]
        rows_svg.append(
            f'<text x="48" y="{ry}" fill="{col}" font-family="{MONO_FONT}" font-size="12.5" font-weight="700">{escape(key):<15}</text>'
            f'<text x="182" y="{ry}" fill="#8b949e" font-family="{MONO_FONT}" font-size="12.5">::</text>'
            f'<text x="206" y="{ry}" fill="#e6edf3" font-family="{MONO_FONT}" font-size="12.5">{escape(val)}</text>'
        )

    # Bottom Telemetry Bars inside Left Pane
    meters = [
        ("COMPUTE", 48, 224, 198, "#00f5ff", "2.8s"),
        ("NEURAL_SYNC", 292, 224, 210, "#bb9af7", "3.4s"),
        ("CLOUD_OPS", 536, 190, 174, "#73daca", "3.0s"),
    ]
    meters_svg: list[str] = []
    for label, mx, mw, fill_w, mcol, mdur in meters:
        min_w = max(40, int(fill_w * 0.72))
        meters_svg.append(
            f'<g transform="translate({mx}, 288)">'
            f'<text x="0" y="0" fill="#8b949e" font-family="{MONO_FONT}" font-size="10" font-weight="700">{label}</text>'
            f'<rect x="0" y="8" width="{mw}" height="8" rx="4" fill="#131c2e" stroke="#1f2b40" stroke-width="1"/>'
            f'<rect x="0" y="8" width="{fill_w}" height="8" rx="4" fill="{mcol}" opacity="0.9">'
            f'<animate attributeName="width" values="{min_w};{fill_w};{min_w}" dur="{mdur}" repeatCount="indefinite"/>'
            f"</rect>"
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX System Diagnostics Terminal and 3D Neural Lattice">
  <defs>
    <linearGradient id="termBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="100%" stop-color="#0d1323"/>
    </linearGradient>
    <radialGradient id="termLatticeAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#bb9af7" stop-opacity="0.20"/>
      <stop offset="60%" stop-color="#00f5ff" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#070b14" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="termScanSweep" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#00f5ff" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#00f5ff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="termLeftClip">
      <rect x="24" y="20" width="732" height="310" rx="14"/>
    </clipPath>
  </defs>

  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#termBg)" stroke="#1f2b40" stroke-width="1.5"/>

  <!-- Left Pane: Cyber Terminal -->
  <rect x="24" y="20" width="732" height="310" rx="14" fill="#090e1a" stroke="#1f2b40" stroke-width="1.4"/>
  <rect x="24" y="20" width="732" height="38" rx="14" fill="#0f172a"/>
  <rect x="24" y="44" width="732" height="14" fill="#0f172a"/>
  <line x1="24" y1="58" x2="756" y2="58" stroke="#1f2b40" stroke-width="1"/>

  <!-- Window Traffic Light Dots -->
  <circle cx="46" cy="39" r="5.5" fill="#ff2a85"/>
  <circle cx="65" cy="39" r="5.5" fill="#ff9e64"/>
  <circle cx="84" cy="39" r="5.5" fill="#39ff14"/>
  <text x="108" y="43" fill="#8b949e" font-family="{MONO_FONT}" font-size="11.5" font-weight="600">SYS_DIAGNOSTICS // ABOUT_ME.SH</text>

  <!-- Animated Scanline Sweep inside Terminal -->
  <g clip-path="url(#termLeftClip)">
    <rect x="24" y="58" width="732" height="36" fill="url(#termScanSweep)">
      <animate attributeName="y" values="40;320;40" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Command Prompt -->
  <text x="48" y="82" fill="#73daca" font-family="{MONO_FONT}" font-size="12.5" font-weight="700">{escape(PROFILE_CONFIG["terminal_prompt"])}</text>
  <rect x="516" y="70" width="8" height="14" fill="#00f5ff">
    <animate attributeName="opacity" values="1;0;1" dur="0.9s" repeatCount="indefinite"/>
  </rect>

  <!-- Telemetry Rows -->
  {"".join(rows_svg)}

  <!-- Bottom Progress Bars -->
  {"".join(meters_svg)}

  <!-- Right Pane: 3D Neural Topology -->
  <rect x="774" y="20" width="402" height="310" rx="14" fill="#090e1a" stroke="#1f2b40" stroke-width="1.4"/>
  {hud_corners(786, 32, 378, 286, size=14, color="#bb9af7", sw=1.6)}
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="118" fill="url(#termLatticeAura)"/>
  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="106" fill="none" stroke="#1f2b40" stroke-width="1" stroke-dasharray="4 5"/>
  <line x1="{cx - 122:.1f}" y1="{cy:.1f}" x2="{cx + 122:.1f}" y2="{cy:.1f}" stroke="#1f2b40" stroke-width="1"/>
  <line x1="{cx:.1f}" y1="{cy - 114:.1f}" x2="{cx:.1f}" y2="{cy + 114:.1f}" stroke="#1f2b40" stroke-width="1"/>

  {"".join(knot_segments)}
  {"".join(knot_nodes)}

  <text x="{cx:.1f}" y="46" text-anchor="middle" fill="#00f5ff" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="1.4">
    3D NEURAL TOPOLOGY // LIVE
  </text>
  <text x="{cx:.1f}" y="314" text-anchor="middle" fill="#8b949e" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="1.1">
    TREFOIL KNOT (2,3) // 56 NODES
  </text>
</svg>'''


# ==============================================================================
# ASSET 4: tech-matrix-3d.svg (1200 x 580)
# ==============================================================================

def generate_tech_matrix_svg() -> str:
    W, H = 1200, 580
    clusters = PROFILE_CONFIG["tech_clusters"]

    # 2x2 Layout of Extruded 3D Cyber-Platforms
    # Each module gets a 536x212 card with 3D extruded bevel walls (dx=12, dy=14)
    positions = [
        (44, 78, "0s"),
        (610, 78, "0.8s"),
        (44, 326, "1.6s"),
        (610, 326, "2.4s"),
    ]

    modules_svg: list[str] = []
    for c_idx, cluster in enumerate(clusters):
        x, y, phase = positions[c_idx]
        w, h = 536, 206
        dx, dy = 10, 12
        acc = cluster["accent"]
        acc_dark = cluster["accent_dark"]

        # 3D Extruded Bottom & Right Depth Walls
        bottom_wall = f"{x},{y + h} {x + w},{y + h} {x + w + dx},{y + h + dy} {x + dx},{y + h + dy}"
        right_wall = f"{x + w},{y} {x + w + dx},{y + dy} {x + w + dx},{y + h + dy} {x + w},{y + h}"

        # Render items as neat crisp chips inside the module
        items = cluster["items"]
        chips_svg: list[str] = []
        cursor_x = x + 20
        cursor_y = y + 66
        max_x = x + w - 20
        for item in items:
            chip_w = max(68, 22 + len(item) * 8.2)
            if cursor_x + chip_w > max_x:
                cursor_x = x + 20
                cursor_y += 40
            chips_svg.append(
                f'<g>'
                f'<rect x="{cursor_x:.1f}" y="{cursor_y:.1f}" width="{chip_w:.1f}" height="29" rx="7" '
                f'fill="{acc_dark}" fill-opacity="0.72" stroke="{acc}" stroke-width="1.15" stroke-opacity="0.78"/>'
                f'<circle cx="{cursor_x + 11:.1f}" cy="{cursor_y + 14.5:.1f}" r="2.6" fill="{acc}"/>'
                f'<text x="{cursor_x + 20:.1f}" y="{cursor_y + 18.5:.1f}" fill="#e6edf3" '
                f'font-family="{MONO_FONT}" font-size="12" font-weight="600">{escape(item)}</text>'
                f'</g>'
            )
            cursor_x += chip_w + 10

        modules_svg.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="4.2s" begin="{phase}" repeatCount="indefinite"/>'
            # 3D Extrusion Shadow & Side Walls
            f'<rect x="{x + dx + 4}" y="{y + dy + 6}" width="{w}" height="{h}" rx="14" fill="#03050a" opacity="0.75"/>'
            f'<polygon points="{bottom_wall}" fill="#0c1526" stroke="{acc}" stroke-width="0.9" stroke-opacity="0.45"/>'
            f'<polygon points="{right_wall}" fill="#08101d" stroke="{acc}" stroke-width="0.9" stroke-opacity="0.35"/>'
            # Main Deck Face
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0b1322" stroke="{acc}" stroke-width="1.5" stroke-opacity="0.88"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="42" rx="14" fill="{acc_dark}" fill-opacity="0.55"/>'
            f'<line x1="{x}" y1="{y + 42}" x2="{x + w}" y2="{y + 42}" stroke="{acc}" stroke-width="1" stroke-opacity="0.4"/>'
            f'<circle cx="{x + 22}" cy="{y + 21}" r="4.5" fill="{acc}">'
            f'<animate attributeName="opacity" values="1;0.35;1" dur="2s" begin="{phase}" repeatCount="indefinite"/>'
            f'</circle>'
            f'<text x="{x + 36}" y="{y + 25.5}" fill="{acc}" font-family="{MONO_FONT}" font-size="13.5" font-weight="800" letter-spacing="1.2">{escape(cluster["title"])}</text>'
            f'<text x="{x + w - 20}" y="{y + 25}" text-anchor="end" fill="#8b949e" font-family="{MONO_FONT}" font-size="11">{len(items)} MODS</text>'
            f'{"".join(chips_svg)}'
            f'</g>'
        )

    # Central Holographic Core Diamond & Fiber-Optic PCB Traces
    trace_paths = [
        ("M 580 182 L 600 182 L 600 286", "#00f5ff"),
        ("M 610 182 L 600 182 L 600 286", "#bb9af7"),
        ("M 580 430 L 600 430 L 600 326", "#ff9e64"),
        ("M 610 430 L 600 430 L 600 326", "#73daca"),
    ]
    traces_svg: list[str] = []
    for idx, (d_str, col) in enumerate(trace_paths):
        pid = f"tmTrace{idx}"
        traces_svg.append(
            f'<path id="{pid}" d="{d_str}" fill="none" stroke="{col}" stroke-width="2" stroke-opacity="0.45"/>'
            f'<circle r="3.6" fill="{col}" filter="url(#tmGlow)">'
            f'<animateMotion dur="2.1s" begin="{idx * 0.45:.2f}s" repeatCount="indefinite"><mpath href="#{pid}"/></animateMotion>'
            f'</circle>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX 3D Architecture Matrix - 30 Integrated Technologies">
  <defs>
    <linearGradient id="tmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="50%" stop-color="#0c1222"/>
      <stop offset="100%" stop-color="#090d1a"/>
    </linearGradient>
    <pattern id="tmGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#162033" stroke-width="0.7"/>
    </pattern>
    <filter id="tmGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#tmBg)" stroke="#1f2b40" stroke-width="1.5"/>
  <rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="16" fill="url(#tmGrid)" opacity="0.6"/>
  {hud_corners(24, 24, W - 48, H - 48, size=18, color="#00f5ff", sw=1.8)}

  <!-- Header Bar -->
  <g transform="translate(46, 46)">
    <circle cx="8" cy="-4" r="4.5" fill="#39ff14">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/>
    </circle>
    <text x="24" y="0" fill="#e6edf3" font-family="{MONO_FONT}" font-size="14.5" font-weight="800" letter-spacing="1.8">
      ARCHITECTURE MATRIX // 30-MODULE INTEGRATED TECH STACK
    </text>
    <text x="1108" y="0" text-anchor="end" fill="#00f5ff" font-family="{MONO_FONT}" font-size="11.5" font-weight="700">
      CLUSTER_SYNC: 100%
    </text>
  </g>

  <!-- Central PCB Traces & Core Diamond -->
  <line x1="595" y1="78" x2="595" y2="544" stroke="#1f2b40" stroke-width="1.5" stroke-dasharray="4 4"/>
  <line x1="44" y1="306" x2="1156" y2="306" stroke="#1f2b40" stroke-width="1.5" stroke-dasharray="4 4"/>
  {"".join(traces_svg)}

  <!-- 4 Extruded 3D Modules -->
  {"".join(modules_svg)}

  <!-- Central Holographic Nexus Diamond (drawn above seam) -->
  <g transform="translate(595, 306)">
    <polygon points="0,-24 24,0 0,24 -24,0" fill="#0b1322" stroke="#00f5ff" stroke-width="2" filter="url(#tmGlow)">
      <animate attributeName="stroke" values="#00f5ff;#bb9af7;#ff2a85;#00f5ff" dur="4s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="0,-11 11,0 0,11 -11,0" fill="#bb9af7" fill-opacity="0.85">
      <animate attributeName="fill-opacity" values="0.4;1;0.4" dur="2s" repeatCount="indefinite"/>
    </polygon>
  </g>
</svg>'''


# ==============================================================================
# ASSET 5: 3d-telemetry-city.svg (1200 x 370)
# ==============================================================================

def generate_telemetry_city_svg() -> str:
    W, H = 1200, 370
    cols, rows = 20, 7
    cx, cy = 602.0, 178.0
    scale = 20.5

    def height_color(hv: float) -> tuple[str, str, str]:
        if hv < 0.9:
            return ("#1b243b", "#131a2c", "#0e1422")
        if hv < 1.8:
            return ("#6d28d9", "#4c1d95", "#3b1578")
        if hv < 2.8:
            return ("#00d4e6", "#0099aa", "#007382")
        return ("#ff2a85", "#c2185b", "#8f1142")

    voxels_svg: list[str] = []
    # Painter's algorithm: back-to-front (increasing x + y)
    cells = sorted(((gx, gy) for gx in range(cols) for gy in range(rows)), key=lambda c: (c[0] + c[1], c[0]))

    for gx, gy in cells:
        # Deterministic organic skyline profile centered in the middle
        dx_c = (gx - 9.5) / 6.5
        dy_c = (gy - 3.0) / 3.0
        envelope = math.exp(-(dx_c * dx_c * 0.45 + dy_c * dy_c * 0.65))
        wave = 0.55 + 0.45 * math.sin(gx * 0.85 + gy * 1.15)
        h_val = 0.35 + 3.45 * envelope * wave
        top_c, left_c, right_c = height_color(h_val)

        # Isometric coordinates centered around grid midpoint
        ox = gx - cols / 2.0 + 0.5
        oy = gy - rows / 2.0 + 0.5
        s = 0.42  # half-width of voxel footprint

        p_top_n = iso(ox - s, oy - s, h_val, cx, cy, scale)
        p_top_e = iso(ox + s, oy - s, h_val, cx, cy, scale)
        p_top_s = iso(ox + s, oy + s, h_val, cx, cy, scale)
        p_top_w = iso(ox - s, oy + s, h_val, cx, cy, scale)

        p_bot_e = iso(ox + s, oy - s, 0.0, cx, cy, scale)
        p_bot_s = iso(ox + s, oy + s, 0.0, cx, cy, scale)
        p_bot_w = iso(ox - s, oy + s, 0.0, cx, cy, scale)

        top_pts = fmt_pts([p_top_n, p_top_e, p_top_s, p_top_w])
        left_pts = fmt_pts([p_top_w, p_top_s, p_bot_s, p_bot_w])
        right_pts = fmt_pts([p_top_s, p_top_e, p_bot_e, p_bot_s])

        phase = ((gx + gy) % 9) * 0.32
        voxels_svg.append(
            f'<g>'
            f'<polygon points="{left_pts}" fill="{left_c}" stroke="#070b14" stroke-width="0.6"/>'
            f'<polygon points="{right_pts}" fill="{right_c}" stroke="#070b14" stroke-width="0.6"/>'
            f'<polygon points="{top_pts}" fill="{top_c}" stroke="#0b1322" stroke-width="0.6">'
            f'<animate attributeName="fill-opacity" values="0.72;1;0.72" dur="3.0s" begin="{phase:.2f}s" repeatCount="indefinite"/>'
            f'</polygon>'
            f'</g>'
        )

        if h_val > 2.65:
            bx, by = iso(ox, oy, h_val + 0.15, cx, cy, scale)
            voxels_svg.append(
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.2" fill="#e6edf3">'
                f'<animate attributeName="opacity" values="0.2;1;0.2" dur="1.8s" begin="{phase:.2f}s" repeatCount="indefinite"/>'
                f'</circle>'
            )

    # Mini Rotating 3D Wireframe Cube inside Right HUD Card
    cube_verts = [
        (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
        (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
    ]
    cube_edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    c_frames = 24
    c_dur = "6s"
    c_cx, c_cy = 1126.0, 96.0
    cube_proj = [
        [project(rotate_euler(v, 0.5 + 2 * math.pi * f / c_frames, 2 * math.pi * f / c_frames, 0.2), c_cx, c_cy, 95.0, 4.5) for v in cube_verts]
        for f in range(c_frames)
    ]
    cube_lines_svg: list[str] = []
    for u, v in cube_edges:
        x1s = [f"{cube_proj[f][u][0]:.1f}" for f in range(c_frames)]
        y1s = [f"{cube_proj[f][u][1]:.1f}" for f in range(c_frames)]
        x2s = [f"{cube_proj[f][v][0]:.1f}" for f in range(c_frames)]
        y2s = [f"{cube_proj[f][v][1]:.1f}" for f in range(c_frames)]
        cube_lines_svg.append(
            f'<line x1="{x1s[0]}" y1="{y1s[0]}" x2="{x2s[0]}" y2="{y2s[0]}" stroke="#00f5ff" stroke-width="1.4" stroke-opacity="0.9">'
            f'{smil_anim("x1", x1s, c_dur)}{smil_anim("y1", y1s, c_dur)}'
            f'{smil_anim("x2", x2s, c_dur)}{smil_anim("y2", y2s, c_dur)}'
            f"</line>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX 3D Isometric Telemetry Skyline">
  <defs>
    <linearGradient id="cityBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="50%" stop-color="#0d1323"/>
      <stop offset="100%" stop-color="#110b22"/>
    </linearGradient>
    <radialGradient id="cityAura" cx="50%" cy="54%" r="44%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#9d4edd" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#070b14" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#cityBg)" stroke="#1f2b40" stroke-width="1.5"/>
  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#cityAura)"/>
  {hud_corners(24, 24, W - 48, H - 48, size=18, color="#bb9af7", sw=1.8)}

  <!-- Top Banner Label -->
  <text x="48" y="50" fill="#00f5ff" font-family="{MONO_FONT}" font-size="13.5" font-weight="800" letter-spacing="1.6">
    ISOMETRIC COMMIT TOPOLOGY // 3D COMPUTE SKYLINE
  </text>
  <text x="48" y="70" fill="#8b949e" font-family="{MONO_FONT}" font-size="11" letter-spacing="1">
    MULTI-DOMAIN VELOCITY  •  SYSTEMS  •  AI  •  CLOUD
  </text>

  <!-- 3D Isometric Voxel Skyline -->
  <g>{"".join(voxels_svg)}</g>

  <!-- Left Floating HUD Callout -->
  <g transform="translate(46, 260)">
    <rect x="0" y="0" width="234" height="68" rx="10" fill="#09101d" fill-opacity="0.88" stroke="#00f5ff" stroke-width="1.2" stroke-opacity="0.7"/>
    <text x="16" y="24" fill="#00f5ff" font-family="{MONO_FONT}" font-size="11" font-weight="700">ACTIVE NODES: 140</text>
    <text x="16" y="42" fill="#e6edf3" font-family="{MONO_FONT}" font-size="10.5">GRID: 20x7 ISOMETRIC VOXEL</text>
    <text x="16" y="57" fill="#73daca" font-family="{MONO_FONT}" font-size="10">SYNC: HIGH-THROUGHPUT</text>
  </g>

  <!-- Right Floating HUD Callout with 3D Wireframe Cube -->
  <g>
    <rect x="932" y="44" width="224" height="98" rx="10" fill="#09101d" fill-opacity="0.88" stroke="#bb9af7" stroke-width="1.2" stroke-opacity="0.75"/>
    <text x="948" y="72" fill="#bb9af7" font-family="{MONO_FONT}" font-size="11" font-weight="700">MULTI-DOMAIN VELOCITY</text>
    <text x="948" y="92" fill="#e6edf3" font-family="{MONO_FONT}" font-size="10.5">KERNEL + CUDA + CLOUD</text>
    <text x="948" y="112" fill="#ff2a85" font-family="{MONO_FONT}" font-size="10.5">PEAK VECTOR: ACTIVE</text>
    <text x="948" y="128" fill="#8b949e" font-family="{MONO_FONT}" font-size="9.5">LIVE TELEMETRY BELOW</text>
    {"".join(cube_lines_svg)}
  </g>
</svg>'''


# ==============================================================================
# ASSET 6: comms-banner.svg (1200 x 105)
# ==============================================================================

def generate_comms_banner_svg() -> str:
    W, H = 1200, 105
    cy = H / 2.0
    sig_bars = []
    for i in range(6):
        bh = 10 + i * 5
        by = 66 - bh
        bx = 1068 + i * 11
        col = "#00f5ff" if i < 4 else "#39ff14"
        sig_bars.append(
            f'<rect x="{bx}" y="{by}" width="6" height="{bh}" rx="1.5" fill="{col}">'
            f'<animate attributeName="opacity" values="0.3;1;0.3" dur="1.8s" begin="{i * 0.2:.1f}s" repeatCount="indefinite"/>'
            f"</rect>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX Communications Uplink Banner">
  <defs>
    <linearGradient id="commsBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="50%" stop-color="#101729"/>
      <stop offset="100%" stop-color="#070b14"/>
    </linearGradient>
    <linearGradient id="commsLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#bb9af7"/>
      <stop offset="100%" stop-color="#ff2a85"/>
    </linearGradient>
  </defs>

  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="16" fill="url(#commsBg)" stroke="url(#commsLine)" stroke-width="1.4"/>
  {hud_corners(20, 18, W - 40, H - 36, size=12, color="#00f5ff", sw=1.6)}

  <!-- Left Animated Radar Beacon -->
  <g transform="translate(88, {cy:.1f})">
    <circle cx="0" cy="0" r="6" fill="#00f5ff"/>
    <circle cx="0" cy="0" r="14" fill="none" stroke="#00f5ff" stroke-width="1.5">
      <animate attributeName="r" values="8;28" dur="2.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="0" cy="0" r="14" fill="none" stroke="#bb9af7" stroke-width="1.3">
      <animate attributeName="r" values="8;28" dur="2.2s" begin="1.1s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0" dur="2.2s" begin="1.1s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- Center Title -->
  <text x="600" y="47" text-anchor="middle" fill="#e6edf3" font-family="{MONO_FONT}" font-size="18" font-weight="800" letter-spacing="2.4">
    UPLINK CHANNELS // CONNECT &amp; FUEL THE HYPERCORE
  </text>
  <text x="600" y="71" text-anchor="middle" fill="#73daca" font-family="{MONO_FONT}" font-size="11.5" letter-spacing="1.4">
    INSTAGRAM  •  X / TWITTER  •  GITHUB  •  BUY ME A COFFEE
  </text>

  <!-- Right Signal Strength Bars -->
  <g>{"".join(sig_bars)}</g>
</svg>'''


# ==============================================================================
# ASSET 7: footer-wave-3d.svg (1200 x 190)
# ==============================================================================

def generate_footer_wave_svg() -> str:
    W, H = 1200, 190
    frames = 30
    dur = "6s"
    cols = 28
    rows = 9
    cx, cy = 600.0, 134.0
    fov, dist = 540.0, 6.2

    # Precompute 3D animated wave surface
    grid_proj: list[list[list[Vec2]]] = []
    for f in range(frames):
        t = 2.0 * math.pi * f / frames
        frame_grid: list[list[Vec2]] = []
        for r in range(rows):
            row_pts: list[Vec2] = []
            y3 = (r - rows / 2.0) * 0.42
            for c in range(cols):
                x3 = (c - cols / 2.0) * 0.48
                z3 = (
                    0.28 * math.sin(x3 * 0.85 + t)
                    + 0.22 * math.cos(y3 * 1.3 - t)
                    + 0.14 * math.sin((x3 + y3) * 0.9 + t)
                )
                # Tilt backward into perspective horizon
                rv = rotate_euler((x3, z3 - 0.55, y3 * 0.8), 0.38, 0.0, 0.0)
                px, py, _ = project(rv, cx, cy, fov, dist)
                row_pts.append((px, py))
            frame_grid.append(row_pts)
        grid_proj.append(frame_grid)

    wave_paths: list[str] = []
    # Horizontal contour ridges
    for r in range(rows):
        d_seq = [
            "M " + " L ".join(f"{grid_proj[f][r][c][0]:.1f} {grid_proj[f][r][c][1]:.1f}" for c in range(cols))
            for f in range(frames)
        ]
        t_row = r / max(1, rows - 1)
        col = "#bb9af7" if t_row < 0.4 else ("#00f5ff" if t_row < 0.8 else "#ff2a85")
        op = 0.22 + 0.55 * t_row
        wave_paths.append(
            f'<path d="{d_seq[0]}" fill="none" stroke="{col}" stroke-width="1.3" stroke-opacity="{op:.2f}">'
            f'{smil_anim("d", d_seq, dur)}'
            f"</path>"
        )

    # Longitudinal cross-ribs (every 2nd column to keep file lean)
    for c in range(0, cols, 2):
        d_seq = [
            "M " + " L ".join(f"{grid_proj[f][r][c][0]:.1f} {grid_proj[f][r][c][1]:.1f}" for r in range(rows))
            for f in range(frames)
        ]
        wave_paths.append(
            f'<path d="{d_seq[0]}" fill="none" stroke="#00f5ff" stroke-width="0.9" stroke-opacity="0.22">'
            f'{smil_anim("d", d_seq, dur)}'
            f"</path>"
        )

    # Rising Ambient Particles
    particles = [
        (160, 150, 110, "#00f5ff", "3.4s", "0s"),
        (340, 165, 118, "#bb9af7", "4.0s", "0.8s"),
        (510, 158, 108, "#ff2a85", "3.2s", "1.4s"),
        (720, 162, 115, "#00f5ff", "3.8s", "0.5s"),
        (910, 155, 112, "#73daca", "3.6s", "1.1s"),
        (1060, 160, 114, "#bb9af7", "4.2s", "0.3s"),
    ]
    particles_svg = "\n".join(
        f'<circle cx="{px}" cy="{y_start}" r="2" fill="{pcol}">'
        f'<animate attributeName="cy" values="{y_start};{y_end}" dur="{pdur}" begin="{pbeg}" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.9;0" dur="{pdur}" begin="{pbeg}" repeatCount="indefinite"/>'
        f"</circle>"
        for px, y_start, y_end, pcol, pdur, pbeg in particles
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="EMKAX 3D Wireframe Synth-Wave Footer">
  <defs>
    <linearGradient id="footBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#070b14"/>
      <stop offset="100%" stop-color="#100c24"/>
    </linearGradient>
    <radialGradient id="footHorizon" cx="50%" cy="62%" r="46%">
      <stop offset="0%" stop-color="#00f5ff" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#9d4edd" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#070b14" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="footClip">
      <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18"/>
    </clipPath>
  </defs>

  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="18" fill="url(#footBg)" stroke="#1f2b40" stroke-width="1.5"/>
  <g clip-path="url(#footClip)">
    <rect x="8" y="8" width="{W - 16}" height="{H - 16}" fill="url(#footHorizon)"/>
    <g>{"".join(wave_paths)}</g>
    {particles_svg}
    {hud_corners(24, 20, W - 48, H - 40, size=14, color="#00f5ff", sw=1.5)}

    <!-- Sign-Off Banner -->
    <rect x="330" y="34" width="540" height="36" rx="18" fill="#080d18" fill-opacity="0.86" stroke="#1f2b40" stroke-width="1.2"/>
    <text x="600" y="57" text-anchor="middle" fill="#e6edf3" font-family="{MONO_FONT}" font-size="13" font-weight="800" letter-spacing="1.8">
      {escape(PROFILE_CONFIG["footer_text"])}
    </text>
  </g>
</svg>'''


# ==============================================================================
# MAIN ENTRYPOINT
# ==============================================================================

def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    generators = {
        "hero-3d-hypercore.svg": generate_hero_svg,
        "divider-pulse.svg": generate_divider_svg,
        "about-terminal.svg": generate_about_terminal_svg,
        "tech-matrix-3d.svg": generate_tech_matrix_svg,
        "3d-telemetry-city.svg": generate_telemetry_city_svg,
        "comms-banner.svg": generate_comms_banner_svg,
        "footer-wave-3d.svg": generate_footer_wave_svg,
    }
    for filename, fn in generators.items():
        out_path = ASSETS_DIR / filename
        svg_text = fn()
        out_path.write_text(svg_text, encoding="utf-8")
        print(f"Generated {out_path.relative_to(ROOT_DIR)} ({len(svg_text.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
