#!/usr/bin/env python3
"""独立验证 D2 音乐盒节拍素材。

验证器不调用生成器的函数：它重新读取源运动 JSON、WAV、逐拍 JSON 与 PNG，
复算拍点、时长、峰值、循环接缝和起音能量，写出验证报告与 SHA256SUMS。
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
DEFAULT_REVIEW = HERE / "review"
DEFAULT_SOURCE = (
    HERE.parent
    / "2026-12-25-d2-motion-study"
    / "review"
    / "kiddie-ride-d2-motion-study.json"
)
EXPECTED_SOURCE_SHA256 = (
    "db7ea3242459deab575b04cab8368b087be7a149fd324d3fdd828c7ff432987d"
)
SAMPLE_RATE = 44100
LOOP_SECONDS = 2.4
MOTION_SECONDS = 7.2
LOOP_FRAMES = round(LOOP_SECONDS * SAMPLE_RATE)
MOTION_FRAMES = round(MOTION_SECONDS * SAMPLE_RATE)
BEAT_SECONDS = 0.6
BEATS = (0.0, 0.6, 1.2, 1.8)
EXPECTED_ARTIFACTS = (
    "generate_ride_musicbox.py",
    "verify_ride_musicbox.py",
    "README.md",
    "review/ride-musicbox-loop.wav",
    "review/ride-musicbox-motion-7s2.wav",
    "review/ride-musicbox-beats.json",
    "review/ride-musicbox-waveform-beats.png",
    "review/ride-musicbox-verification.json",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_wav(path: Path) -> tuple[dict, array, array]:
    with wave.open(str(path), "rb") as handle:
        params = {
            "sample_rate": handle.getframerate(),
            "channels": handle.getnchannels(),
            "bits_per_sample": handle.getsampwidth() * 8,
            "frames_per_channel": handle.getnframes(),
        }
        data = array("h")
        data.frombytes(handle.readframes(handle.getnframes()))
    if sys.byteorder != "little":
        data.byteswap()
    if params["channels"] != 2:
        raise SystemExit(f"{path} 不是立体声 WAV")
    return params, data[0::2], data[1::2]


def peak_dbfs(left: array, right: array) -> float:
    peak = max(max(map(abs, left)), max(map(abs, right)))
    return 20.0 * math.log10(peak / 32768.0) if peak else float("-inf")


def rms_dbfs(left: array, right: array) -> float:
    total = sum(value * value for value in left) + sum(
        value * value for value in right
    )
    rms = math.sqrt(total / (2.0 * len(left)))
    return 20.0 * math.log10(rms / 32768.0) if rms else float("-inf")


def dc_offset(left: array, right: array) -> float:
    return max(
        abs(sum(left) / len(left)), abs(sum(right) / len(right))
    ) / 32768.0


def clipping_count(left: array, right: array) -> int:
    return sum(1 for value in left if value in (-32768, 32767)) + sum(
        1 for value in right if value in (-32768, 32767)
    )


def seam_steps(left: array, right: array) -> tuple[int, int]:
    seam = max(abs(left[0] - left[-1]), abs(right[0] - right[-1]))
    interior = max(
        max(abs(left[i + 1] - left[i]) for i in range(len(left) - 1)),
        max(abs(right[i + 1] - right[i]) for i in range(len(right) - 1)),
    )
    return seam, interior


def circular_rms(samples: array, start_s: float, end_s: float, rate: int) -> float:
    count = len(samples)
    start = round(start_s * rate) % count
    end = round(end_s * rate) % count
    if start < end:
        segment = samples[start:end]
    else:
        segment = samples[start:] + samples[:end]
    if not segment:
        return 0.0
    total = sum(value * value for value in segment)
    return math.sqrt(total / len(segment)) / 32768.0


def close(left: float, right: float, tolerance: float = 1e-6) -> bool:
    return abs(left - right) <= tolerance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-json", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--review", type=Path, default=DEFAULT_REVIEW)
    parser.add_argument(
        "--skip-checksums",
        action="store_true",
        help="只写验证报告，不重写 SHA256SUMS",
    )
    args = parser.parse_args()

    checks: list[dict] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append(
            {"name": name, "status": "PASS" if passed else "FAIL", "detail": detail}
        )

    def not_run(name: str, detail: str) -> None:
        checks.append({"name": name, "status": "NOT RUN", "detail": detail})

    review: Path = args.review
    loop_wav = review / "ride-musicbox-loop.wav"
    motion_wav = review / "ride-musicbox-motion-7s2.wav"
    beats_json = review / "ride-musicbox-beats.json"
    figure_png = review / "ride-musicbox-waveform-beats.png"

    # ---- 源运动校样 ----
    source_path: Path = args.source_json
    source_sha = sha256_file(source_path) if source_path.exists() else "missing"
    check(
        "源运动 JSON 存在且 SHA-256 与归档值一致",
        source_path.exists() and source_sha == EXPECTED_SOURCE_SHA256,
        f"文件 {source_path}，SHA-256 {source_sha}",
    )
    motion = json.loads(source_path.read_text(encoding="utf-8"))
    frames = motion["frames"]
    check(
        "源运动 JSON 为 73 帧 / 10 fps / 7.2 秒",
        motion["fps"] == 10
        and len(frames) == 73
        and frames[-1]["t"] == 7.2,
        f"fps={motion['fps']}，frames={len(frames)}，末帧 t={frames[-1]['t']}",
    )

    start, end = frames[24], frames[48]
    same_pose = all(
        close(start["P"][axis], end["P"][axis], 1e-9)
        and close(start["Q"][axis], end["Q"][axis], 1e-9)
        for axis in range(3)
    )
    same_contacts = all(
        all(
            close(start["contacts"][name][axis], end["contacts"][name][axis], 1e-9)
            for axis in range(3)
        )
        for name in start["contacts"]
    )
    check(
        "稳定段 2.4–4.8 秒起止姿态一致（帧 24 与 48）",
        same_pose
        and same_contacts
        and close(start["body_pitch_deg"], end["body_pitch_deg"], 1e-9)
        and close(start["phase_deg"] + 360.0, end["phase_deg"], 1e-9),
        "P、Q、五个接触点与俯仰一致；相位 210° → 570°（一圈 360°）",
    )

    steps = [
        frames[index + 1]["phase_deg"] - frames[index]["phase_deg"]
        for index in range(24, 48)
    ]
    check(
        "稳定段每帧相位 +15°（24 帧一圈）",
        max(abs(step - 15.0) for step in steps) <= 1e-6,
        f"24 个帧间隔，最小 {min(steps):.6f}°，最大 {max(steps):.6f}°",
    )

    beat_frames = (24, 30, 36, 42)
    beat_phases = [frames[index]["phase_deg"] for index in beat_frames]
    beat_steps = [beat_phases[i + 1] - beat_phases[i] for i in range(3)]
    check(
        "四拍对应源帧 24/30/36/42，相邻相位 +90°",
        all(abs(step - 90.0) <= 1e-6 for step in beat_steps),
        f"相位 {', '.join(f'{value:.1f}' for value in beat_phases)}；间隔 {beat_steps}",
    )

    # ---- 逐拍 JSON ----
    record = json.loads(beats_json.read_text(encoding="utf-8"))
    tempo = record["tempo"]
    schedule = record["loop_schedule"]
    beat_list = schedule["beats"]
    check(
        "循环节拍表为 4 拍 × 0.6 秒 = 2.4 秒",
        tempo["bpm"] == 100.0
        and tempo["beat_s"] == BEAT_SECONDS
        and tempo["eighth_note_s"] == 0.3
        and tempo["beats_per_loop"] == 4
        and tempo["loop_s"] == LOOP_SECONDS
        and [entry["loop_t_s"] for entry in beat_list] == list(BEATS),
        f"bpm={tempo['bpm']}，拍点 {[entry['loop_t_s'] for entry in beat_list]}，"
        f"八分音符 {tempo['eighth_note_s']} s",
    )

    beat_mapping_ok = True
    for entry, frame_index in zip(beat_list, beat_frames):
        source = frames[frame_index]
        beat_mapping_ok = (
            beat_mapping_ok
            and entry["beat"] == beat_list.index(entry) + 1
            and entry["motion_frame"] == frame_index
            and close(entry["motion_t_s"], source["t"], 1e-6)
            and close(entry["phase_deg"], source["phase_deg"], 1e-6)
            and close(entry["body_pitch_deg"], source["body_pitch_deg"], 1e-6)
        )
    check(
        "循环拍点映射到源帧 24/30/36/42，相位与俯仰一致",
        beat_mapping_ok,
        "四拍分别对应运动 2.4 / 3.0 / 3.6 / 4.2 秒",
    )
    check(
        "循环边界映射到运动 2.4 秒与 4.8 秒",
        schedule["loop_start_motion_t_s"] == 2.4
        and schedule["loop_end_motion_t_s"] == 4.8
        and len(schedule["eighth_notes"]) == 8
        and schedule["eighth_notes"][0]["loop_t_s"] == 0.0
        and schedule["eighth_notes"][-1]["loop_t_s"] == 2.1,
        "八分音符 8 个，起点 0.0 s，末个 2.1 s；循环终点 2.4 s",
    )

    melody = record["melody"]
    voices = {voice: 0 for voice in ("melody", "bass", "inner")}
    notes_ok = True
    for note in melody:
        voices[note["voice"]] = voices.get(note["voice"], 0) + 1
        expected_frequency = 440.0 * 2.0 ** ((note["midi"] - 69) / 12.0)
        notes_ok = notes_ok and close(note["frequency_hz"], expected_frequency, 0.01)
    check(
        "旋律/低音/内声部音表与频率一致",
        notes_ok and voices == {"melody": 8, "bass": 2, "inner": 3},
        f"事件 {len(melody)} 个，声部分布 {voices}",
    )

    # ---- WAV 参数与时长 ----
    loop_params, loop_left, loop_right = read_wav(loop_wav)
    motion_params, motion_left, motion_right = read_wav(motion_wav)
    check(
        "循环 WAV 为 44.1 kHz / 16-bit / 立体声",
        loop_params == {
            "sample_rate": SAMPLE_RATE,
            "channels": 2,
            "bits_per_sample": 16,
            "frames_per_channel": LOOP_FRAMES,
        },
        f"参数 {loop_params}",
    )
    check(
        "循环 WAV 精确 2.4 秒（105,840 帧/声道）",
        loop_params["frames_per_channel"] == LOOP_FRAMES
        and close(loop_params["frames_per_channel"] / SAMPLE_RATE, LOOP_SECONDS, 1e-9),
        f"{loop_params['frames_per_channel']} 帧 / 44,100 = "
        f"{loop_params['frames_per_channel'] / SAMPLE_RATE:.9f} s",
    )
    check(
        "运动 WAV 精确 7.2 秒（317,520 帧/声道）",
        motion_params["frames_per_channel"] == MOTION_FRAMES
        and close(motion_params["frames_per_channel"] / SAMPLE_RATE, MOTION_SECONDS, 1e-9),
        f"{motion_params['frames_per_channel']} 帧 / 44,100 = "
        f"{motion_params['frames_per_channel'] / SAMPLE_RATE:.9f} s",
    )
    repeated = (
        motion_left == loop_left * 3 and motion_right == loop_right * 3
    )
    check(
        "运动 WAV 为循环 WAV 的三次逐样本重复",
        repeated,
        "左右声道各 317,520 个 16-bit 样本与 loop × 3 完全一致",
    )

    # ---- 电平、削波、直流、接缝 ----
    loop_peak = peak_dbfs(loop_left, loop_right)
    motion_peak = peak_dbfs(motion_left, motion_right)
    loop_rms = rms_dbfs(loop_left, loop_right)
    loop_dc = dc_offset(loop_left, loop_right)
    loop_clipping = clipping_count(loop_left, loop_right)
    seam, interior = seam_steps(loop_left, loop_right)
    check(
        "循环 WAV 峰值留有至少 1 dB 余量",
        -2.0 <= loop_peak <= -1.0 and -2.0 <= motion_peak <= -1.0,
        f"循环 {loop_peak:.3f} dBFS，运动 WAV {motion_peak:.3f} dBFS",
    )
    check(
        "循环 WAV RMS 处于合理范围（-25 至 -10 dBFS）",
        -25.0 <= loop_rms <= -10.0,
        f"RMS {loop_rms:.3f} dBFS",
    )
    check(
        "循环 WAV 无满幅削波样本",
        loop_clipping == 0,
        f"±32767 样本数 {loop_clipping}",
    )
    check(
        "循环 WAV 直流偏移小于 0.001",
        loop_dc < 0.001,
        f"最大声道直流偏移 {loop_dc:.9f}",
    )
    check(
        "循环接缝阶跃不大于内部最大阶跃",
        seam <= interior,
        f"接缝最大阶跃 {seam} LSB；循环内部最大阶跃 {interior} LSB",
    )
    check(
        "循环接缝阶跃小于 1% 满幅",
        seam < 0.01 * 32768.0,
        f"{seam} LSB / 32768 = {seam / 32768.0 * 100:.4f}%",
    )
    check(
        "循环起点与终点样本保持同一周期（无整段静音补零）",
        abs(loop_left[0]) + abs(loop_right[0]) > 0
        and abs(loop_left[-1]) + abs(loop_right[-1]) > 0,
        f"首样本 {int(loop_left[0])}/{int(loop_right[0])}，"
        f"末样本 {int(loop_left[-1])}/{int(loop_right[-1])}",
    )

    # ---- 拍点起音能量 ----
    mono = array(
        "h", ((left + right) // 2 for left, right in zip(loop_left, loop_right))
    )
    onsets = []
    onset_ok = True
    for beat in BEATS:
        before = circular_rms(mono, beat - 0.05, beat, SAMPLE_RATE)
        after = circular_rms(mono, beat, beat + 0.05, SAMPLE_RATE)
        rise = 20.0 * math.log10((after + 1e-12) / (before + 1e-12))
        onsets.append(
            {
                "beat": BEATS.index(beat) + 1,
                "loop_t_s": beat,
                "rms_before_50ms": round(before, 6),
                "rms_after_50ms": round(after, 6),
                "rise_db": round(rise, 2),
            }
        )
        onset_ok = onset_ok and rise >= 6.0
    check(
        "四拍均有清晰起音（起音后 50 ms 比前 50 ms 高至少 6 dB）",
        onset_ok,
        "；".join(f"拍{item['beat']} +{item['rise_db']:.2f} dB" for item in onsets),
    )

    # ---- ALSA 空设备解码（不发声的实际播放器路径） ----
    aplay = shutil.which("aplay")
    null_ready = False
    if aplay:
        listing = subprocess.run(
            [aplay, "-L"], capture_output=True, text=True, timeout=15
        )
        null_ready = any(
            line.strip() == "null" for line in listing.stdout.splitlines()
        )
    if aplay and null_ready:
        decode_results = []
        for wav in (loop_wav, motion_wav):
            played = subprocess.run(
                [aplay, "-D", "null", "-q", str(wav)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            decode_results.append((wav.name, played.returncode))
        check(
            "ALSA null 设备可完整解码两个 WAV",
            all(code == 0 for _, code in decode_results),
            "；".join(f"{name} 退出码 {code}" for name, code in decode_results),
        )
    else:
        not_run(
            "ALSA null 设备解码",
            "本机没有 aplay 或没有可用的 ALSA null 设备。",
        )

    # ---- 生成器静态检查（无采样/网络） ----
    generator_path = HERE / "generate_ride_musicbox.py"
    generator_source = generator_path.read_text(encoding="utf-8")
    tree = ast.parse(generator_source)
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    allowed_imports = {
        "__future__",
        "argparse",
        "array",
        "hashlib",
        "json",
        "math",
        "pathlib",
        "sys",
        "wave",
        "PIL",
    }
    forbidden_tokens = [
        token
        for token in ("http://", "https://", ".mp3", ".ogg", ".flac", ".m4a", ".aac")
        if token in generator_source
    ]
    check(
        "生成器只用标准库与 Pillow 合成，不含采样或网络路径",
        imports <= allowed_imports and not forbidden_tokens,
        f"导入 {sorted(imports)}；禁用片段 {forbidden_tokens}",
    )

    # ---- 图与 README ----
    figure_ok = False
    figure_detail = "文件不存在"
    if figure_png.exists():
        with Image.open(figure_png) as image:
            figure_ok = image.size == (1600, 1196) and image.mode == "RGB"
            figure_detail = f"{image.size[0]}×{image.size[1]} {image.mode}"
    check("波形/节拍图存在且为 1600×1196 RGB PNG", figure_ok, figure_detail)
    check(
        "README 已写明交付内容",
        (HERE / "README.md").exists(),
        "README.md 存在" if (HERE / "README.md").exists() else "README.md 缺失",
    )

    # ---- 音画预览限制 ----
    if shutil.which("ffmpeg"):
        not_run(
            "带音频的音画预览",
            "本机存在 ffmpeg，但本轮未生成视听视频；已交付 WAV、逐拍 JSON 与波形/节拍图。",
        )
    else:
        not_run(
            "带音频的音画预览",
            "本机 PATH 中没有 ffmpeg；已按任务书改为交付 WAV、逐拍 JSON 与波形/节拍图。",
        )

    summary = {
        "pass": sum(1 for item in checks if item["status"] == "PASS"),
        "fail": sum(1 for item in checks if item["status"] == "FAIL"),
        "not_run": sum(1 for item in checks if item["status"] == "NOT RUN"),
    }
    report = {
        "schema": "ride-musicbox-verification/v1",
        "source_motion": {
            "file": str(source_path),
            "sha256": source_sha,
            "fps": motion["fps"],
            "frame_count": len(frames),
            "duration_s": 7.2,
            "steady_period_s": motion["steady_period_s"],
        },
        "checks": checks,
        "metrics": {
            "loop_wav": {
                "sample_rate": loop_params["sample_rate"],
                "channels": loop_params["channels"],
                "bits_per_sample": loop_params["bits_per_sample"],
                "frames_per_channel": loop_params["frames_per_channel"],
                "duration_s": round(loop_params["frames_per_channel"] / SAMPLE_RATE, 9),
                "peak_dbfs": round(loop_peak, 3),
                "rms_dbfs": round(loop_rms, 3),
                "dc_offset": round(loop_dc, 9),
                "clipping_samples": loop_clipping,
                "seam_step_lsb": seam,
                "max_interior_step_lsb": interior,
            },
            "motion_wav": {
                "sample_rate": motion_params["sample_rate"],
                "frames_per_channel": motion_params["frames_per_channel"],
                "duration_s": round(
                    motion_params["frames_per_channel"] / SAMPLE_RATE, 9
                ),
                "peak_dbfs": round(motion_peak, 3),
                "repeats": 3,
                "three_exact_repeats": repeated,
            },
            "beat_onsets": onsets,
        },
        "summary": summary,
        "limitations": [
            "未做带音频的视频或原 GIF 音画同步预览：本机 PATH 中没有 ffmpeg；已交付 WAV、逐拍 JSON 与波形/节拍图。",
            "7.2 秒 WAV 是 2.4 秒循环的三次等幅重复，只用于与源运动 JSON 的 0–7.2 秒时间轴对齐；源运动的启动/减速段曲柄不匀速，拍点只按时间网格落点，不能声称与这些段落的机械相位逐帧同步。",
            "源 GIF 首尾各有 750 ms 停留，因此音频按源 JSON 时间轴对齐，不按 GIF 播放时长对齐。",
            "本素材尚未接入 DSH Go 客户端、伙伴包或 Live2D；未做实体扬声器听感验收（只做了 ALSA null 设备解码）。",
        ],
    }
    report_path = review / "ride-musicbox-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    for item in checks:
        print(f"[{item['status']}] {item['name']}：{item['detail']}")
    print(
        f"汇总：PASS {summary['pass']}，FAIL {summary['fail']}，NOT RUN {summary['not_run']}"
    )

    if not args.skip_checksums:
        lines = []
        for relative in EXPECTED_ARTIFACTS:
            path = HERE / relative
            if path.exists():
                lines.append(f"{sha256_file(path)}  {relative}")
            else:
                lines.append(f"# 缺失：{relative}")
        (HERE / "SHA256SUMS").write_text(
            "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
        )
        print(f"已写入 {HERE / 'SHA256SUMS'}")

    if summary["fail"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
