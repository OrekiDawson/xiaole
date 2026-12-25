#!/usr/bin/env python3
"""生成 D2 摇摇车原创八音盒节拍素材。

脚本只使用 Python 标准库合成音频（绘图使用环境中已有的 Pillow）：

1. 读取主仓库已归档的 73 帧无声运动校样 JSON，并核对来源 SHA-256；
2. 用加法合成写出原创八音盒循环：100 BPM、4 拍、2.4 秒，正好对应
   稳定摇摆 2.4 秒一圈；音符尾音与早期反射均按环形写入，循环首尾连续；
3. 输出 2.4 秒无缝循环 WAV、7.2 秒三次循环 WAV、逐拍与逐音时间表 JSON
   以及波形/节拍图。

所有音色均由正弦分音与包络计算得到，不采样任何已授权或未授权的音乐，
也不调用外部音频服务。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEFAULT_MOTION = (
    HERE.parent
    / "2026-12-25-d2-motion-study"
    / "review"
    / "kiddie-ride-d2-motion-study.json"
)
# 主仓库归档文件的内容摘要；换了源文件就拒绝生成，避免节拍与旧数据错配。
MOTION_SHA256 = "db7ea3242459deab575b04cab8368b087be7a149fd324d3fdd828c7ff432987d"

SAMPLE_RATE = 44100
BPM = 100.0
BEAT_S = 60.0 / BPM
EIGHTH_S = BEAT_S / 2.0
BEATS_PER_LOOP = 4
LOOP_S = BEAT_S * BEATS_PER_LOOP
LOOP_FRAMES = round(LOOP_S * SAMPLE_RATE)
MOTION_DURATION_S = 7.2
MOTION_FRAMES = round(MOTION_DURATION_S * SAMPLE_RATE)
LOOP_REPEATS = 3
PEAK_TARGET = 0.85

# 每个八分音符位置上的旋律；和声为 C 大调四拍一小节（C | G）。
# (声部, 循环内起点秒, MIDI 音高, 音名, 力度, 声像 -1 左 .. +1 右)
NOTE_EVENTS = (
    ("melody", 0.0, 72, "C5", 0.95, -0.15),
    ("melody", 0.3, 76, "E5", 0.72, 0.10),
    ("melody", 0.6, 79, "G5", 0.82, -0.10),
    ("melody", 0.9, 84, "C6", 0.78, 0.15),
    ("melody", 1.2, 83, "B5", 0.90, 0.20),
    ("melody", 1.5, 86, "D6", 0.72, -0.05),
    ("melody", 1.8, 79, "G5", 0.82, 0.10),
    ("melody", 2.1, 74, "D5", 0.78, -0.10),
    ("bass", 0.0, 60, "C4", 0.55, 0.00),
    ("bass", 1.2, 55, "G3", 0.58, 0.00),
    ("inner", 0.0, 67, "G4", 0.30, -0.35),
    ("inner", 1.2, 71, "B4", 0.32, 0.35),
    ("inner", 1.8, 74, "D5", 0.26, 0.25),
)

# 八音盒音色的近似分音（频率比、相对幅度、衰减时间倍率）。
# 2.756 与 5.404 是不谐和分音，用来保留金属梳齿的清脆感。
PARTIALS = (
    (1.000, 1.000, 1.00),
    (2.000, 0.280, 0.55),
    (2.756, 0.160, 0.38),
    (4.000, 0.090, 0.28),
    (5.404, 0.055, 0.20),
    (7.000, 0.030, 0.15),
)

# 少量环形早期反射，给干声一点小空间感，同时保持循环周期性。
EARLY_REFLECTIONS = (
    (0.013, 0.120, False),
    (0.019, 0.090, True),
    (0.029, 0.060, False),
    (0.037, 0.050, True),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_motion(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != MOTION_SHA256:
        raise SystemExit(
            "源运动 JSON 的 SHA-256 与归档值不一致，已停止生成：\n"
            f"  期望 {MOTION_SHA256}\n  实际 {digest}\n  文件 {path}"
        )
    motion = json.loads(raw)
    if motion["fps"] != 10 or len(motion["frames"]) != 73:
        raise SystemExit("源运动 JSON 的帧率或帧数不符合已归档的 73 帧 / 10 fps")
    if motion["stages_s"] != [0, 2.4, 4.8, 7.2]:
        raise SystemExit("源运动 JSON 的段落边界不是 0 / 2.4 / 4.8 / 7.2 秒")
    return motion, digest


def motion_frame(motion: dict, index: int) -> dict:
    frame = motion["frames"][index]
    if abs(frame["t"] - index / motion["fps"]) > 1e-9:
        raise SystemExit(f"源运动 JSON 第 {index} 帧的时间与帧率不一致")
    return frame


def build_schedule(motion: dict, motion_digest: str) -> dict:
    beat_frames = [24 + 6 * step for step in range(BEATS_PER_LOOP)]
    beats = []
    for step, frame_index in enumerate(beat_frames):
        frame = motion_frame(motion, frame_index)
        beats.append(
            {
                "beat": step + 1,
                "loop_t_s": round(step * BEAT_S, 6),
                "motion_t_s": round(frame["t"], 6),
                "motion_frame": frame_index,
                "phase_deg": round(frame["phase_deg"], 6),
                "body_pitch_deg": round(frame["body_pitch_deg"], 6),
                "crank_turn": round(step / BEATS_PER_LOOP, 6),
                "accent": "strong" if step % 2 == 0 else "weak",
            }
        )

    eighth_notes = []
    for step in range(8):
        frame_index = 24 + 3 * step
        frame = motion_frame(motion, frame_index)
        eighth_notes.append(
            {
                "eighth": step + 1,
                "loop_t_s": round(step * EIGHTH_S, 6),
                "motion_t_s": round(frame["t"], 6),
                "motion_frame": frame_index,
                "phase_deg": round(frame["phase_deg"], 6),
                "body_pitch_deg": round(frame["body_pitch_deg"], 6),
            }
        )

    motion_beats = []
    for step in range(12):
        frame_index = step * 6
        frame = motion_frame(motion, frame_index)
        motion_beats.append(
            {
                "beat": step + 1,
                "t_s": round(step * BEAT_S, 6),
                "motion_frame": frame_index,
                "loop_index": step // BEATS_PER_LOOP,
                "loop_beat": step % BEATS_PER_LOOP + 1,
                "phase_deg": round(frame["phase_deg"], 6),
                "body_pitch_deg": round(frame["body_pitch_deg"], 6),
                "crank_quarter_turn_aligned": 4 <= step <= 7,
            }
        )

    return {
        "loop_schedule": {
            "loop_start_motion_t_s": 2.4,
            "loop_end_motion_t_s": 4.8,
            "beats": beats,
            "eighth_notes": eighth_notes,
        },
        "motion_schedule": {
            "duration_s": 7.2,
            "loop_boundaries_s": [0.0, 2.4, 4.8, 7.2],
            "steady_window_s": [2.4, 4.8],
            "steady_loop_index": 1,
            "steady_beats": [5, 6, 7, 8],
            "beats": motion_beats,
            "note": (
                "仅稳定段 2.4–4.8 秒的拍点与曲柄每 90° 对齐；启动和减速段"
                "节拍仍为 100 BPM，但机械相位不匀速。"
            ),
        },
    }


def note_frequency(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def decay_constant(frequency: float, voice: str) -> float:
    if voice == "bass":
        return 0.42
    if voice == "inner":
        return 0.36
    return 0.32 * (440.0 / frequency) ** 0.25


def pan_gains(pan: float) -> tuple[float, float]:
    angle = (max(-1.0, min(1.0, pan)) + 1.0) * math.pi / 4.0
    return math.cos(angle), math.sin(angle)


def synthesize_loop() -> tuple[array, array]:
    left = [0.0] * LOOP_FRAMES
    right = [0.0] * LOOP_FRAMES
    attack_frames = max(1, round(0.0012 * SAMPLE_RATE))

    for voice, onset_s, midi, _name, velocity, pan in NOTE_EVENTS:
        onset = round(onset_s * SAMPLE_RATE)
        if onset >= LOOP_FRAMES:
            raise SystemExit(f"音符起点 {onset_s} 秒超出循环长度")
        frequency = note_frequency(midi)
        tau = decay_constant(frequency, voice)
        gain_l, gain_r = pan_gains(pan)
        rendered = min(LOOP_FRAMES, int(math.ceil(9.0 * tau * SAMPLE_RATE)))

        for offset in range(rendered):
            time_s = offset / SAMPLE_RATE
            attack = 1.0
            if offset < attack_frames:
                attack = 0.5 - 0.5 * math.cos(math.pi * offset / attack_frames)
            sample = 0.0
            for ratio, amplitude, decay_factor in PARTIALS:
                partial_tau = tau * decay_factor
                sample += (
                    amplitude
                    * math.exp(-time_s / partial_tau)
                    * math.sin(2.0 * math.pi * frequency * ratio * time_s)
                )
            sample *= attack * velocity
            # 环绕写入：越过循环终点的尾音回到开头，保证首尾属于同一个周期。
            index = (onset + offset) % LOOP_FRAMES
            left[index] += sample * gain_l
            right[index] += sample * gain_r

    left, right = add_early_reflections(left, right)

    mean_l = sum(left) / LOOP_FRAMES
    mean_r = sum(right) / LOOP_FRAMES
    left = [value - mean_l for value in left]
    right = [value - mean_r for value in right]

    peak = max(max(map(abs, left)), max(map(abs, right)))
    if peak <= 0.0:
        raise SystemExit("合成结果为空，无法归一化")
    scale = PEAK_TARGET / peak
    left = [value * scale for value in left]
    right = [value * scale for value in right]
    return quantize(left), quantize(right)


def add_early_reflections(
    left: list[float], right: list[float]
) -> tuple[list[float], list[float]]:
    out_l = left[:]
    out_r = right[:]
    for delay_s, gain, cross in EARLY_REFLECTIONS:
        delay = round(delay_s * SAMPLE_RATE)
        src_l, src_r = (right, left) if cross else (left, right)
        for index in range(LOOP_FRAMES):
            target = index + delay
            if target >= LOOP_FRAMES:
                target -= LOOP_FRAMES
            out_l[target] += gain * src_l[index]
            out_r[target] += gain * src_r[index]
    return out_l, out_r


def quantize(samples: list[float]) -> array:
    return array(
        "h",
        (max(-32768, min(32767, int(round(value * 32767.0)))) for value in samples),
    )


def write_wav(path: Path, left: array, right: array) -> None:
    if len(left) != len(right):
        raise SystemExit("左右声道长度不一致")
    data = array("h")
    for sample_l, sample_r in zip(left, right):
        data.append(sample_l)
        data.append(sample_r)
    if sys.byteorder != "little":
        data.byteswap()
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE)
        handle.writeframes(data.tobytes())


def audio_metrics(left: array, right: array) -> dict:
    peak = max(max(map(abs, left)), max(map(abs, right)))
    rms = math.sqrt(
        (sum(sample * sample for sample in left) + sum(sample * sample for sample in right))
        / (2.0 * len(left))
    )
    seam = max(abs(left[0] - left[-1]), abs(right[0] - right[-1]))
    interior = max(
        max(abs(left[i + 1] - left[i]) for i in range(len(left) - 1)),
        max(abs(right[i + 1] - right[i]) for i in range(len(right) - 1)),
    )
    return {
        "frames_per_channel": len(left),
        "duration_s": round(len(left) / SAMPLE_RATE, 9),
        "peak_dbfs": round(20.0 * math.log10(peak / 32768.0), 3),
        "rms_dbfs": round(20.0 * math.log10(rms / 32768.0), 3),
        "dc_offset_max": round(
            max(abs(sum(left) / len(left)), abs(sum(right) / len(right))) / 32768.0, 9
        ),
        "seam_step_lsb": seam,
        "max_interior_step_lsb": interior,
    }


def build_record(
    motion: dict,
    motion_digest: str,
    motion_path: Path,
    loop_metrics: dict,
    motion_metrics: dict,
    schedule: dict,
) -> dict:
    notes = []
    for voice, onset_s, midi, name, velocity, pan in NOTE_EVENTS:
        notes.append(
            {
                "voice": voice,
                "t_s": round(onset_s, 6),
                "midi": midi,
                "note": name,
                "frequency_hz": round(note_frequency(midi), 4),
                "velocity": velocity,
                "pan": pan,
            }
        )

    try:
        relative_path = motion_path.resolve().relative_to(
            HERE.parents[4].resolve()
        ).as_posix()
    except ValueError:
        relative_path = motion_path.as_posix()

    return {
        "schema": "ride-musicbox-beats/v1",
        "title": "小鲸童摇摇车·原创八音盒节拍",
        "generator": "generate_ride_musicbox.py",
        "source_motion": {
            "path": relative_path,
            "sha256": motion_digest,
            "fps": motion["fps"],
            "frame_count": len(motion["frames"]),
            "duration_s": 7.2,
            "steady_period_s": motion["steady_period_s"],
            "stages_s": motion["stages_s"],
            "steady_window_s": [2.4, 4.8],
            "steady_frames": [24, 48],
        },
        "tempo": {
            "bpm": BPM,
            "beat_s": round(BEAT_S, 9),
            "eighth_note_s": round(EIGHTH_S, 9),
            "meter": "4/4",
            "beats_per_loop": BEATS_PER_LOOP,
            "loop_s": round(LOOP_S, 9),
            "crank_quarter_turns_per_loop": 4,
            "crank_degrees_per_beat": 90.0,
        },
        "audio": {
            "sample_rate": SAMPLE_RATE,
            "channels": 2,
            "bits_per_sample": 16,
            "loop": {
                "file": "ride-musicbox-loop.wav",
                "peak_dbfs": loop_metrics["peak_dbfs"],
                "rms_dbfs": loop_metrics["rms_dbfs"],
                "frames_per_channel": loop_metrics["frames_per_channel"],
                "duration_s": loop_metrics["duration_s"],
                "seamless": True,
            },
            "motion": {
                "file": "ride-musicbox-motion-7s2.wav",
                "repeats": LOOP_REPEATS,
                "peak_dbfs": motion_metrics["peak_dbfs"],
                "rms_dbfs": motion_metrics["rms_dbfs"],
                "frames_per_channel": motion_metrics["frames_per_channel"],
                "duration_s": motion_metrics["duration_s"],
                "timeline_note": (
                    "与源运动 JSON 的 0–7.2 秒时间轴对齐；源 GIF 首尾另有 "
                    "750 ms 停留，因此不按 GIF 播放时长做音画同步。"
                ),
            },
        },
        "loop_schedule": schedule["loop_schedule"],
        "melody": notes,
        "motion_schedule": schedule["motion_schedule"],
        "verification": {
            "file": "ride-musicbox-verification.json",
            "note": "时长、峰值、循环接缝与拍点对齐的独立检查见该文件。",
        },
    }


FONT_REGULAR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_FALLBACK = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"

INK = (36, 52, 63)
MUTED = (107, 122, 134)
GRID = (214, 220, 225)
BORDER = (206, 211, 216)
PANEL = (255, 255, 255)
PAGE = (250, 249, 245)
BLUE = (47, 111, 159)
BLUE_FILL = (184, 213, 232)
ORANGE = (217, 130, 43)
GREEN = (46, 139, 111)
TEAL = (30, 132, 132)
STAGE_TINTS = (
    (232, 242, 250),
    (225, 245, 234),
    (252, 240, 226),
)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size, index=2)
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, size)


def read_wav(path: Path) -> tuple[array, array]:
    with wave.open(str(path), "rb") as handle:
        if handle.getnchannels() != 2 or handle.getsampwidth() != 2:
            raise SystemExit(f"{path} 不是 16-bit 立体声 WAV")
        data = array("h")
        data.frombytes(handle.readframes(handle.getnframes()))
    if sys.byteorder != "little":
        data.byteswap()
    return data[0::2], data[1::2]


def peak_envelope(left: array, right: array, columns: int) -> list[float]:
    env = []
    total = len(left)
    for column in range(columns):
        start = column * total // columns
        end = max(start + 1, (column + 1) * total // columns)
        peak = 0
        for index in range(start, end):
            value = abs(left[index])
            if abs(right[index]) > value:
                value = abs(right[index])
            if value > peak:
                peak = value
        env.append(peak / 32768.0)
    return env


def draw_centered(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, font, fill) -> None:
    width = draw.textlength(text, font=font)
    draw.text((x - width / 2.0, y), text, font=font, fill=fill)


def draw_right(draw: ImageDraw.ImageDraw, x: float, y: float, text: str, font, fill) -> None:
    width = draw.textlength(text, font=font)
    draw.text((x - width, y), text, font=font, fill=fill)


def draw_dashed_vline(draw: ImageDraw.ImageDraw, x: float, y0: float, y1: float, fill, dash: int = 6, gap: int = 5) -> None:
    y = y0
    while y < y1:
        draw.line((x, y, x, min(y + dash, y1)), fill=fill, width=1)
        y += dash + gap


def draw_figure(
    motion: dict,
    loop_wav: Path,
    motion_wav: Path,
    output_path: Path,
    loop_metrics: dict,
) -> None:
    left_loop, right_loop = read_wav(loop_wav)
    left_motion, right_motion = read_wav(motion_wav)

    width, height = 1600, 1196
    image = Image.new("RGB", (width, height), PAGE)
    draw = ImageDraw.Draw(image)
    font_title = load_font(40, bold=True)
    font_sub = load_font(19)
    font_section = load_font(23, bold=True)
    font_tiny = load_font(15)
    font_small = load_font(17)
    font_note = load_font(16, bold=True)
    font_stage = load_font(16, bold=True)

    draw.text((72, 34), "小鲸童摇摇车 · 原创八音盒节拍", font=font_title, fill=INK)
    draw.text(
        (74, 92),
        "100 BPM · 4 拍 = 2.4 s = 稳定摇摆一圈 · 44.1 kHz / 16-bit / 立体声 · 纯代码合成",
        font=font_sub,
        fill=MUTED,
    )

    left, right = 92, 1540
    panel_width = right - left
    total_s = 7.2

    # ---- 面板一：7.2 秒运动对齐波形 ----
    draw.text((left, 136), "① 7.2 s 运动对齐波形（2.4 s 循环 × 3）", font=font_section, fill=INK)
    top, bottom = 172, 458
    draw.rectangle((left, top, right, bottom), fill=PANEL, outline=BORDER)
    stage_bounds = (0.0, 2.4, 4.8, 7.2)
    for index, tint in enumerate(STAGE_TINTS):
        x0 = left + (stage_bounds[index] / total_s) * panel_width
        x1 = left + (stage_bounds[index + 1] / total_s) * panel_width
        draw.rectangle((x0, top + 1, x1, bottom - 1), fill=tint)
    for boundary in stage_bounds[1:-1]:
        x = left + (boundary / total_s) * panel_width
        draw.line((x, top, x, bottom), fill=(170, 178, 184), width=2)

    env = peak_envelope(left_motion, right_motion, panel_width)
    center_y = (top + bottom) / 2.0 + 4.0
    half = 74.0
    upper = []
    lower = []
    for column, value in enumerate(env):
        x = left + column + 0.5
        height_px = value * half * 2.0
        upper.append((x, center_y - height_px / 2.0))
        lower.append((x, center_y + height_px / 2.0))
    draw.polygon(upper + list(reversed(lower)), fill=BLUE_FILL, outline=BLUE)
    draw.line((left, center_y, right, center_y), fill=GRID, width=1)

    for step in range(13):
        t_s = step * 0.6
        x = left + (t_s / total_s) * panel_width
        draw.line((x, bottom - 26, x, bottom - 16), fill=MUTED, width=1)
        if 0 < step < 12:
            draw.line((x, top, x, bottom), fill=(205, 211, 216), width=1)
    for t_s in (0.0, 1.2, 2.4, 3.6, 4.8, 6.0, 7.2):
        x = left + (t_s / total_s) * panel_width
        draw_centered(draw, x, bottom - 28, f"{t_s:.1f} s", font_tiny, MUTED)

    stage_labels = (
        "启动 0–2.4 s（加速半圈）",
        "稳定摇摆 2.4–4.8 s（匀速一圈，循环基准）",
        "减速停稳 4.8–7.2 s（减速半圈）",
    )
    for index, label in enumerate(stage_labels):
        x0 = left + (stage_bounds[index] / total_s) * panel_width
        x1 = left + (stage_bounds[index + 1] / total_s) * panel_width
        draw_centered(draw, (x0 + x1) / 2.0, top + 8, label, font_stage, INK)
    draw.text((left + 8, bottom - 48), "拍点刻度 0.6 s", font=font_tiny, fill=MUTED)

    # ---- 面板二：运动相位与俯仰 ----
    draw.text((left, 484), "② 源运动相位与俯仰（73 帧 / 10 fps）", font=font_section, fill=INK)
    top2, bottom2 = 520, 794
    draw.rectangle((left, top2, right, bottom2), fill=PANEL, outline=BORDER)
    steady_x0 = left + (2.4 / total_s) * panel_width
    steady_x1 = left + (4.8 / total_s) * panel_width
    draw.rectangle((steady_x0, top2 + 1, steady_x1, bottom2 - 1), fill=(232, 248, 238))
    for boundary in (2.4, 4.8):
        x = left + (boundary / total_s) * panel_width
        draw.line((x, top2, x, bottom2), fill=(170, 178, 184), width=2)

    plot_top, plot_bottom = top2 + 28, bottom2 - 34
    plot_height = plot_bottom - plot_top

    def x_of(t_s: float) -> float:
        return left + (t_s / total_s) * panel_width

    def y_pitch(value: float) -> float:
        return plot_top + (3.2 - value) / 6.4 * plot_height

    def y_phase(value: float) -> float:
        return plot_top + (760.0 - value) / 760.0 * plot_height

    draw.line((left, y_pitch(0.0), right, y_pitch(0.0)), fill=GRID, width=1)
    pitch_points = []
    phase_points = []
    for frame in motion["frames"]:
        x = x_of(frame["t"])
        pitch_points.append((x, y_pitch(frame["body_pitch_deg"])))
        phase_points.append((x, y_phase(frame["phase_deg"])))
    draw.line(pitch_points, fill=ORANGE, width=2)
    draw.line(phase_points, fill=TEAL, width=2)

    for step in range(4):
        frame_index = 24 + 6 * step
        frame = motion["frames"][frame_index]
        x = x_of(frame["t"])
        y = y_pitch(frame["body_pitch_deg"])
        draw.line((x, top2 + 24, x, bottom2 - 30), fill=(120, 150, 140), width=1)
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=ORANGE)
        draw_centered(draw, x, bottom2 - 26, f"拍{step + 1}", font_tiny, MUTED)

    draw.text((left + 10, top2 + 6), "俯仰角（°）", font=font_tiny, fill=ORANGE)
    draw_right(draw, right - 10, top2 + 6, "曲柄相位（°，未折叠）", font=font_tiny, fill=TEAL)
    for value in (-3.0, -1.5, 0.0, 1.5, 3.0):
        y = y_pitch(value)
        draw.line((left, y, left + 6, y), fill=ORANGE, width=1)
        draw_right(draw, left - 6, y - 9, f"{value:g}", font_tiny, MUTED)
    for value in (0, 380, 760):
        y = y_phase(value)
        draw.line((right - 6, y, right, y), fill=TEAL, width=1)
        draw.text((right + 6, y - 9), f"{value}", font=font_tiny, fill=MUTED)

    # ---- 面板三：2.4 秒循环放大 ----
    draw.text((left, 818), "③ 2.4 s 无缝循环放大（四拍与八分音符）", font=font_section, fill=INK)
    top3, bottom3 = 854, 1118
    draw.rectangle((left, top3, right, bottom3), fill=PANEL, outline=BORDER)
    for index, tint in enumerate(((232, 242, 250), (252, 240, 226))):
        x0 = left + index * 0.5 * panel_width
        x1 = left + (index + 1) * 0.5 * panel_width
        draw.rectangle((x0, top3 + 1, x1, bottom3 - 1), fill=tint)

    env_loop = peak_envelope(left_loop, right_loop, panel_width)
    center3 = 982.0
    half3 = 60.0
    upper3 = []
    lower3 = []
    for column, value in enumerate(env_loop):
        x = left + column + 0.5
        height_px = value * half3 * 2.0
        upper3.append((x, center3 - height_px / 2.0))
        lower3.append((x, center3 + height_px / 2.0))
    draw.polygon(upper3 + list(reversed(lower3)), fill=BLUE_FILL, outline=BLUE)
    draw.line((left, center3, right, center3), fill=GRID, width=1)

    for step in range(9):
        t_s = step * 0.3
        x = left + (t_s / 2.4) * panel_width
        if step % 2 == 0:
            draw.line((x, top3, x, bottom3), fill=(180, 188, 194), width=1)
            draw.line((x, bottom3 - 26, x, bottom3 - 14), fill=MUTED, width=1)
        else:
            draw_dashed_vline(draw, x, top3 + 26, bottom3 - 26, fill=(196, 202, 207))
    for step in range(5):
        t_s = step * 0.6
        x = left + (t_s / 2.4) * panel_width
        if step < 4:
            label = f"拍 {step + 1}"
        else:
            label = "循环接缝 2.4 s"
        if step == 4:
            draw_right(draw, x - 6, bottom3 - 24, label, font_tiny, MUTED)
        else:
            draw_centered(draw, x, bottom3 - 24, label, font_tiny, MUTED)
    for t_s in (0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4):
        x = left + (t_s / 2.4) * panel_width
        draw_centered(draw, x, bottom3 - 42, f"{t_s:.1f}", font_tiny, MUTED)

    melody_notes = (
        (0.0, "C5"),
        (0.3, "E5"),
        (0.6, "G5"),
        (0.9, "C6"),
        (1.2, "B5"),
        (1.5, "D6"),
        (1.8, "G5"),
        (2.1, "D5"),
    )
    for t_s, name in melody_notes:
        x = left + (t_s / 2.4) * panel_width
        draw_centered(draw, x, top3 + 30, name, font_note, BLUE)

    draw_centered(
        draw,
        left + panel_width * 0.25,
        top3 + 7,
        "C 大调",
        font_stage,
        (60, 100, 140),
    )
    draw_centered(
        draw,
        left + panel_width * 0.75,
        top3 + 7,
        "G 大调",
        font_stage,
        (150, 95, 40),
    )
    draw.text(
        (left + 8, bottom3 - 72),
        "旋律：C5 E5 G5 C6 B5 D6 G5 D5　低音：C4(0.0 s) G3(1.2 s)　内声部：G4(0.0 s) B4(1.2 s) D5(1.8 s)",
        font=font_small,
        fill=INK,
    )

    draw.text(
        (left, 1146),
        "来源：2026-12-25-d2-motion-study（73 帧 / 10 fps / 7.2 s，SHA-256 "
        + MOTION_SHA256[:12]
        + "…）；逐拍时间表见 ride-musicbox-beats.json。图由 generate_ride_musicbox.py 生成。",
        font=font_tiny,
        fill=MUTED,
    )
    draw.text(
        (left, 1168),
        f"循环 WAV：{loop_metrics['frames_per_channel']} 帧/声道 = {loop_metrics['duration_s']:.3f} s，"
        f"峰值 {loop_metrics['peak_dbfs']:.2f} dBFS；未使用采样或付费音频服务。",
        font=font_tiny,
        fill=MUTED,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--motion-json",
        type=Path,
        default=DEFAULT_MOTION,
        help="主仓库已归档的 73 帧运动校样 JSON",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=HERE / "review",
        help="输出目录（默认 review/）",
    )
    args = parser.parse_args()

    motion, motion_digest = load_motion(args.motion_json)
    schedule = build_schedule(motion, motion_digest)
    loop_left, loop_right = synthesize_loop()

    output_dir: Path = args.output
    output_dir.mkdir(parents=True, exist_ok=True)
    loop_wav = output_dir / "ride-musicbox-loop.wav"
    motion_wav = output_dir / "ride-musicbox-motion-7s2.wav"
    beats_json = output_dir / "ride-musicbox-beats.json"
    figure_png = output_dir / "ride-musicbox-waveform-beats.png"

    write_wav(loop_wav, loop_left, loop_right)
    write_wav(motion_wav, loop_left * LOOP_REPEATS, loop_right * LOOP_REPEATS)

    loop_metrics = audio_metrics(loop_left, loop_right)
    motion_metrics = audio_metrics(loop_left * LOOP_REPEATS, loop_right * LOOP_REPEATS)

    record = build_record(
        motion,
        motion_digest,
        args.motion_json,
        loop_metrics,
        motion_metrics,
        schedule,
    )
    with beats_json.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")

    draw_figure(motion, loop_wav, motion_wav, figure_png, loop_metrics)

    print(f"循环 WAV：{loop_wav}")
    print(f"运动 WAV：{motion_wav}")
    print(f"节拍 JSON：{beats_json}")
    print(f"波形节拍图：{figure_png}")
    print(
        f"循环 {loop_metrics['frames_per_channel']} 帧/声道（{loop_metrics['duration_s']:.3f} s），"
        f"峰值 {loop_metrics['peak_dbfs']:.3f} dBFS，RMS {loop_metrics['rms_dbfs']:.3f} dBFS，"
        f"循环接缝阶跃 {loop_metrics['seam_step_lsb']} LSB / 内部最大阶跃 "
        f"{loop_metrics['max_interior_step_lsb']} LSB"
    )


if __name__ == "__main__":
    main()
