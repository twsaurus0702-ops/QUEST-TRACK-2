"""꼬끼오 소리.

week-03 폴더(또는 exe 옆)에 kkokkio.wav 파일이 있으면 그걸 쓰고,
없으면 고무 닭 소리를 직접 합성해서 임시 폴더에 만든다(인터넷에서 받지 않음).
"""
import math
import os
import random
import struct
import sys
import tempfile
import wave

RATE = 22050


def _segment(dur, f0, f1, amp, vib=0.0, vib_hz=0.0, phase0=0.0):
    """주파수가 f0 -> f1 로 변하는 '꽥' 소리 한 토막 (배음을 섞어 고무 소리처럼)."""
    n = int(RATE * dur)
    out = []
    phase = phase0
    for i in range(n):
        u = i / n
        f = f0 + (f1 - f0) * u
        f *= 1 + vib * math.sin(2 * math.pi * vib_hz * i / RATE)
        phase += 2 * math.pi * f / RATE
        s = 0.0
        for k, w in ((1, 1.0), (2, 0.7), (3, 0.5), (4, 0.3), (5, 0.2), (6, 0.12)):
            s += w * math.sin(k * phase)
        s += random.uniform(-0.12, 0.12)      # 숨소리 같은 잡음
        env = min(1.0, u / 0.06) * (1 - u) ** 0.6   # 빠르게 커졌다 서서히 작아짐
        out.append(s * env * amp)
    return out, phase


def make_wav(path):
    random.seed(7)
    samples = []
    # 꼬(짧게 올라감) - 끼(높고 찢어지게) - 오~(길게 내려감, 떨림)
    for dur, f0, f1, amp, vib, vib_hz in (
        (0.13, 380, 640, 0.55, 0.0, 0.0),
        (0.04, 0, 0, 0.0, 0.0, 0.0),
        (0.17, 900, 1300, 0.6, 0.02, 30),
        (0.04, 0, 0, 0.0, 0.0, 0.0),
        (0.55, 1050, 480, 0.6, 0.06, 26),
    ):
        if amp == 0.0:
            samples += [0.0] * int(RATE * dur)
        else:
            seg, _ = _segment(dur, f0, f1, amp, vib, vib_hz)
            samples += seg
    peak = max(abs(x) for x in samples) or 1.0
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(32000 * x / peak)) for x in samples))


def sound_path():
    here = os.path.dirname(os.path.abspath(sys.argv[0] if getattr(sys, "frozen", False) else __file__))
    mine = os.path.join(here, "kkokkio.wav")
    if os.path.exists(mine):
        return mine
    path = os.path.join(tempfile.gettempdir(), "malrang_kkokkio.wav")
    if not os.path.exists(path):
        make_wav(path)
    return path


def play(path):
    """소리를 비동기로 재생한다(펫이 멈추지 않음). 실패하면 조용히 넘어간다."""
    if not path:
        return
    try:
        import winsound
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception as err:
        print("소리를 재생하지 못했어요:", err)
