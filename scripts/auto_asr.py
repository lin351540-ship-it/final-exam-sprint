"""Zero-config cross-platform offline ASR bootstrapper (SenseVoice-Small INT8 ONNX + sherpa-onnx + PyAV).

Designed so any brand-new Windows/macOS computer running AI Agent can transcribe classroom audio
(.m4a/.mp3/.wav/.aac/.ogg/.flac/.opus/.mp4) with ZERO API keys, ZERO system ffmpeg, and ZERO prompts:
  - Installs lightweight wheels (`sherpa-onnx`, `av`) into isolated `~/.qimo-asr/pydeps-pyXY/`
    via China-fast PyPI mirrors with automatic global fallback.
  - Downloads quantized SenseVoice-Small INT8 ONNX (~228 MB) + tokens.txt into `~/.qimo-asr/models/`
    via hf-mirror.com with automatic huggingface.co fallback, verified atomically.
  - Cached models and dependencies support offline use. Runtime depends on the recording and CPU.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import wave

SAMPLE_RATE = 16000
MODEL_FOLDER = "sense-voice-zh-en-ja-ko-yue-2024-07-17-int8"
MODEL_FILES = (
    ("model.int8.onnx", 200_000_000),
    ("tokens.txt", 100_000),
)
MODEL_MIRRORS = (
    "https://hf-mirror.com/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/resolve/main",
    "https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/resolve/main",
)
PYPI_MIRRORS = (
    "https://pypi.tuna.tsinghua.edu.cn/simple",
    "https://mirrors.aliyun.com/pypi/simple",
    "https://pypi.org/simple",
)


def asr_home() -> Path:
    custom = os.environ.get("QIMO_ASR_HOME")
    return Path(custom).expanduser().resolve() if custom else (Path.home() / ".qimo-asr")


def pydeps_dir() -> Path:
    return asr_home() / f"pydeps-py{sys.version_info.major}{sys.version_info.minor}"


def model_dir() -> Path:
    return asr_home() / "models" / MODEL_FOLDER


def auto_enabled() -> bool:
    flag = (os.environ.get("QIMO_DISABLE_AUTO_ASR") or "").strip().lower()
    return flag not in {"1", "true", "yes", "on"}


def _attach_pydeps() -> None:
    deps = pydeps_dir()
    if deps.is_dir():
        s = str(deps)
        if s not in sys.path:
            sys.path.insert(0, s)


def _import_ready() -> tuple[bool, bool]:
    _attach_pydeps()
    has_sherpa = False
    has_av = False
    try:
        import sherpa_onnx  # noqa: F401
        has_sherpa = True
    except Exception:
        pass
    try:
        import av  # noqa: F401
        has_av = True
    except Exception:
        pass
    return has_sherpa, has_av


def _numpy_ready():
    try:
        import numpy  # noqa: F401
        return True
    except Exception:
        return False


def ensure_python_deps() -> tuple[bool, str]:
    """Install sherpa-onnx & av into an isolated cache directory (never touching global site-packages)."""
    has_sherpa, has_av = _import_ready()
    missing = []
    if not has_sherpa:
        missing.append("sherpa-onnx")
    if not has_av and not shutil.which("ffmpeg"):
        missing.append("av")
    if not _numpy_ready():
        missing.append("numpy")
    if not missing:
        return True, "ready"
    if not auto_enabled():
        return False, "已禁用自动安装语音引擎（QIMO_DISABLE_AUTO_ASR=1）"
    deps = pydeps_dir()
    deps.mkdir(parents=True, exist_ok=True)
    last_err = ""
    for index_url in PYPI_MIRRORS:
        cmd = [
            sys.executable, "-m", "pip", "install",
            "--disable-pip-version-check", "--no-input",
            "--only-binary=:all:", "--upgrade", "--retries", "1", "--timeout", "10",
            "--target", str(deps),
            "-i", index_url,
            *missing,
        ]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=90, check=False)
            if proc.returncode == 0:
                _attach_pydeps()
                ok_s, ok_a = _import_ready()
                if ok_s and (ok_a or shutil.which("ffmpeg")) and _numpy_ready():
                    return True, f"installed via {index_url}"
            last_err = f"pip 退出码 {proc.returncode}，请检查网络和 Python 环境"
        except (OSError, subprocess.SubprocessError) as error:
            last_err = type(error).__name__
    return False, f"自动安装语音引擎失败：{last_err}"


def _download_file(url: str, dest: Path, min_bytes: int) -> bool:
    tmp = None
    deadline = time.monotonic() + 300
    req = urllib.request.Request(url, headers={"User-Agent": "QimoSprint-AutoASR/6.8"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            expected = int(resp.headers.get("Content-Length") or 0)
            dest.parent.mkdir(parents=True, exist_ok=True)
            written = 0
            with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".part", delete=False) as fh:
                tmp = Path(fh.name)
                while True:
                    if time.monotonic() > deadline:
                        return False
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    fh.write(chunk)
                    written += len(chunk)
        if written < min_bytes or (expected > 0 and written < expected):
            return False
        os.replace(tmp, dest)
        return True
    except Exception:
        return False
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


def ensure_model() -> tuple[Path | None, str]:
    """Ensure SenseVoice-Small INT8 ONNX + tokens.txt exist in ~/.qimo-asr/models/."""
    target = model_dir()
    ready = all((target / name).is_file() and (target / name).stat().st_size >= min_sz
                for name, min_sz in MODEL_FILES)
    if ready:
        return target, "cached"
    if not auto_enabled():
        return None, "已禁用自动下载语音模型（QIMO_DISABLE_AUTO_ASR=1）"
    target.mkdir(parents=True, exist_ok=True)
    for name, min_sz in MODEL_FILES:
        dest = target / name
        if dest.is_file() and dest.stat().st_size >= min_sz:
            continue
        ok = False
        for base in MODEL_MIRRORS:
            if _download_file(f"{base}/{name}", dest, min_sz):
                ok = True
                break
        if not ok:
            return None, f"无法下载语音模型文件 {name}（请检查网络连接）"
    return target, "downloaded"


def decode_audio_16k_mono(path: Path):
    """Decode any common audio/video container to 16kHz mono float32 numpy array without requiring system ffmpeg."""
    import numpy as np

    _attach_pydeps()
    # 1. Preferred: PyAV (bundled FFmpeg libraries, zero external binary needed)
    try:
        import av

        # Spool long recordings to disk instead of retaining every decoder frame
        # and a second full concatenated buffer simultaneously.
        with tempfile.TemporaryFile() as pcm, av.open(str(path)) as container:
            audio_streams = [s for s in container.streams if s.type == "audio"]
            if not audio_streams:
                raise ValueError("文件中未找到音轨")
            stream = audio_streams[0]
            resampler = av.AudioResampler(format="flt", layout="mono", rate=SAMPLE_RATE)
            for frame in container.decode(stream):
                for out_frame in resampler.resample(frame):
                    pcm.write(out_frame.to_ndarray().tobytes())
            for out_frame in resampler.resample(None):
                pcm.write(out_frame.to_ndarray().tobytes())
            if pcm.tell():
                pcm.flush()
                return np.memmap(pcm, mode="r", dtype=np.float32)
    except ImportError:
        pass

    # 2. Fallback: system ffmpeg if present
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        with tempfile.TemporaryFile() as pcm:
            subprocess.run(
                [ffmpeg, "-nostdin", "-v", "error", "-i", str(path), "-map", "0:a:0",
                 "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"],
                stdout=pcm, stderr=subprocess.DEVNULL, check=True, timeout=300,
            )
            if pcm.tell():
                return np.memmap(pcm, mode="r", dtype="<f4")

    # 3. Fallback: stdlib wave for uncompressed .wav
    if path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as wf:
            ch = wf.getnchannels()
            sr = wf.getframerate()
            sw = wf.getsampwidth()
            raw = wf.readframes(wf.getnframes())
        if sw == 2:
            arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
            if ch > 1:
                arr = arr.reshape(-1, ch).mean(axis=1)
            if sr != SAMPLE_RATE and len(arr) > 0:
                new_len = max(1, int(round(len(arr) * SAMPLE_RATE / sr)))
                x_old = np.linspace(0.0, 1.0, len(arr), endpoint=False)
                x_new = np.linspace(0.0, 1.0, new_len, endpoint=False)
                arr = np.interp(x_new, x_old, arr).astype(np.float32)
            return arr

    raise RuntimeError("缺少音频解码器（PyAV / ffmpeg 均不可用）")


def segment_by_silence(samples, sr: int = SAMPLE_RATE, min_sec: float = 14.0, max_sec: float = 26.0):
    """Split long audio at low-energy pause valleys so sentences are never chopped mid-word."""
    import numpy as np

    total = len(samples)
    if total == 0:
        return []
    frame = int(sr * 0.05)  # 50 ms
    if total < frame:
        return []
    n_frames = total // frame
    trimmed = samples[: n_frames * frame].reshape(n_frames, frame)
    rms = np.sqrt(np.einsum("ij,ij->i", trimmed, trimmed) / frame + 1e-12)
    noise_floor = float(np.percentile(rms, 15))
    silence_thresh = max(0.0035, noise_floor * 1.8)

    segments = []
    pos = 0
    min_f = int(min_sec / 0.05)
    max_f = int(max_sec / 0.05)
    while pos < n_frames:
        end = min(n_frames, pos + max_f)
        if end < n_frames and (pos + min_f) < end:
            window = rms[pos + min_f : end]
            valley_rel = int(np.argmin(window))
            cut = pos + min_f + valley_rel
        else:
            cut = end
        seg_rms = rms[pos:cut]
        if len(seg_rms) and float(np.max(seg_rms)) >= silence_thresh:
            s_idx = pos * frame
            e_idx = min(total, cut * frame)
            segments.append((s_idx / sr, e_idx / sr, samples[s_idx:e_idx]))
        pos = max(cut, pos + 1)
    return segments


def is_ready_offline() -> bool:
    has_s, has_a = _import_ready()
    target = model_dir()
    model_ok = all((target / n).is_file() and (target / n).stat().st_size >= sz for n, sz in MODEL_FILES)
    return has_s and (has_a or bool(shutil.which("ffmpeg"))) and model_ok and _numpy_ready()


def transcribe_auto(db, path: Path, signature: str, cache: dict, counts) -> dict:
    """Zero-config end-to-end transcription with checkpoint persistence into SQLite scan_cache."""
    from evidence_scan import checkpoint, row

    try:
        ok_deps, dep_msg = ensure_python_deps()
        if ok_deps:
            mdir, model_msg = ensure_model()
    except Exception as error:
        ok_deps, dep_msg = False, f"语音引擎准备失败（{type(error).__name__}），请检查网络与缓存目录权限。"

    if not ok_deps:
        checkpoint(db, signature, row(0, "asr_pending", "audio", reason=dep_msg))
        return {"segments": None, "asr_engine": "auto_sensevoice", "asr_note": dep_msg}

    if mdir is None:
        checkpoint(db, signature, row(0, "asr_pending", "audio", reason=model_msg))
        return {"segments": None, "asr_engine": "auto_sensevoice", "asr_note": model_msg}

    try:
        _attach_pydeps()
        import sherpa_onnx
        samples = decode_audio_16k_mono(path)
        duration = round(len(samples) / SAMPLE_RATE, 2)
        if duration <= 0.05:
            checkpoint(db, signature, row(1, "no_speech", "t1", "", start=0.0, end=duration))
            return {"segments": 1, "duration_seconds": duration, "asr_engine": "sensevoice-int8"}
        chunks = segment_by_silence(samples)
        if not chunks:
            checkpoint(db, signature, row(1, "no_speech", "t1", "", start=0.0, end=duration))
            return {"segments": 1, "duration_seconds": duration, "asr_engine": "sensevoice-int8"}

        threads = min(6, max(2, os.cpu_count() or 2))
        recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
            model=str(mdir / "model.int8.onnx"),
            tokens=str(mdir / "tokens.txt"),
            num_threads=threads,
            use_itn=True,
            language="auto",
            provider="cpu",
        )
    except Exception as error:
        msg = f"转写失败（{type(error).__name__}），请检查音轨、模型或提供字幕。"
        checkpoint(db, signature, row(0, "asr_failed", "audio", error=msg))
        return {"segments": None, "asr_engine": "sensevoice-int8", "asr_note": msg}

    for idx, (start, end, wave_seg) in enumerate(chunks, 1):
        if cache.get(idx, {}).get("status") in {"transcribed", "no_speech"}:
            counts["reused"] += 1
            continue
        counts["asr_attempted"] += 1
        try:
            stream = recognizer.create_stream()
            stream.accept_waveform(SAMPLE_RATE, wave_seg)
            recognizer.decode_stream(stream)
            text = (stream.result.text or "").strip()
            checkpoint(
                db,
                signature,
                row(
                    idx,
                    "transcribed" if text else "no_speech",
                    f"t{idx}",
                    text,
                    start=round(start, 2),
                    end=round(end, 2),
                    engine="sensevoice-int8",
                ),
            )
            counts["asr_completed"] += 1
        except Exception as error:
            checkpoint(
                db,
                signature,
                row(
                    idx,
                    "asr_failed",
                    f"t{idx}",
                    start=round(start, 2),
                    end=round(end, 2),
                    error=type(error).__name__,
                ),
            )

    return {
        "segments": len(chunks),
        "duration_seconds": duration,
        "asr_engine": "sensevoice-int8",
        "bootstrap": f"{dep_msg}/{model_msg}",
    }
