"""Opt-in CPU transcription of local audio using an already installed model."""

from math import ceil, isfinite
import os
from pathlib import Path
import subprocess

from evidence_scan import checkpoint, row

SEGMENT_SECONDS = 300
FORMATS = "mp3,wav,mov,m4a,3gp,3g2,mj2,aac,ogg,flac,asf"


def run(name, args, timeout):
    return subprocess.run([name, *args], capture_output=True, check=True, timeout=timeout).stdout


def transcribe(db, path, signature, cache, model_path, counts):
    options = ["-v", "error", "-protocol_whitelist", "file,pipe",
               "-format_whitelist", FORMATS]
    try:
        duration = float(run("ffprobe", [*options, "-show_entries", "format=duration",
                                        "-of", "csv=p=0", str(path)], 90).strip())
        if not isfinite(duration) or duration <= 0:
            raise ValueError("音频时长不可用")
        if not (Path(model_path) / "model.bin").is_file():
            raise ValueError("未找到本地 CTranslate2 model.bin")
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from faster_whisper import WhisperModel
    except (OSError, ImportError, ValueError, subprocess.SubprocessError) as error:
        checkpoint(db, signature, row(0, "asr_failed", "audio", error=type(error).__name__ + "：音频或本地转写工具不可用"))
        return {"segments": None}
    model = None
    for window in range(ceil(duration / SEGMENT_SECONDS)):
        position = window + 1
        if cache.get(position, {}).get("status") in {"transcribed", "no_speech"}:
            counts["reused"] += 1
            continue
        start = window * SEGMENT_SECONDS
        end = min(duration, start + SEGMENT_SECONDS)
        counts["asr_attempted"] += 1
        try:
            import numpy as np
            if model is None:
                model = WhisperModel(model_path, device="cpu", compute_type="int8", local_files_only=True)
            pcm = run("ffmpeg", [*options, "-ss", str(start), "-i", str(path), "-t", str(end-start),
                                 "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"], 120)
            if not pcm:
                raise ValueError("音频段解码为空")
            audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768
            segments = [
                {"start": min(end, start + segment.start), "end": min(end, start + segment.end), "text": segment.text.strip()}
                for segment in model.transcribe(audio, vad_filter=True)[0] if segment.text.strip()
            ]
            text = "\n".join(segment["text"] for segment in segments)
            checkpoint(db, signature, row(position, "transcribed" if text else "no_speech", f"t{position}",
                                          text, start=start, end=end, segments=segments))
            counts["asr_completed"] += 1
        except (OSError, RuntimeError, ValueError, ImportError, subprocess.SubprocessError) as error:
            checkpoint(db, signature, row(position, "asr_failed", f"t{position}", start=start, end=end,
                                          error=type(error).__name__ + "：音频段解码或转写失败"))
            if model is None:
                break
    total = ceil(duration / SEGMENT_SECONDS)
    # A failed model startup can leave later windows untouched. Record those windows explicitly.
    if model is None:
        for index in range(position + 1, total + 1):
            if index not in cache:
                start = (index - 1) * SEGMENT_SECONDS
                checkpoint(db, signature, row(index, "asr_pending", f"t{index}", start=start,
                                              end=min(duration, start + SEGMENT_SECONDS)))
    return {"segments": total, "duration_seconds": duration, "window_seconds": SEGMENT_SECONDS}
