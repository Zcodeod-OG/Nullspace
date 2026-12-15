"""Whisper-mode preset: the first, cheapest way to leak less sound sideways.

The chain is:
1. High-pass around 300 Hz. Bass can't be aimed by laptop speakers and
   travels everywhere, so we remove it.
2. Presence boost around 3 kHz. Keeps speech clear for the person in front,
   so the overall level can be lower.
3. Compression. Tames loud peaks so quiet parts stay audible at a lower volume.
4. Volume cap. The output never goes above a fixed peak level.

This module works offline on numpy arrays. It is a prototype for tuning the
settings before porting them to a real-time Mac app.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy import signal


@dataclass(frozen=True)
class WhisperPreset:
    highpass_hz: float = 300.0
    highpass_order: int = 4
    presence_hz: float = 3000.0
    presence_gain_db: float = 6.0
    presence_q: float = 0.9
    comp_threshold_db: float = -30.0
    comp_ratio: float = 4.0
    comp_attack_ms: float = 5.0
    comp_release_ms: float = 120.0
    cap_dbfs: float = -12.0

    def to_dict(self) -> dict:
        return asdict(self)


def db_to_lin(db: float | np.ndarray) -> float | np.ndarray:
    return 10.0 ** (np.asarray(db) / 20.0)


def lin_to_db(x: float | np.ndarray, floor: float = 1e-12) -> float | np.ndarray:
    return 20.0 * np.log10(np.maximum(np.abs(x), floor))


def peaking_eq_sos(f0: float, gain_db: float, q: float, sr: int) -> np.ndarray:
    """RBJ audio-EQ-cookbook peaking filter as one second-order section."""
    a = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * f0 / sr
    alpha = np.sin(w0) / (2.0 * q)
    b = np.array([1 + alpha * a, -2 * np.cos(w0), 1 - alpha * a])
    den = np.array([1 + alpha / a, -2 * np.cos(w0), 1 - alpha / a])
    return np.concatenate([b / den[0], den / den[0]])[None, :]


def design_filters(preset: WhisperPreset, sr: int) -> np.ndarray:
    """All linear filters of the preset as one SOS cascade."""
    hp = signal.butter(preset.highpass_order, preset.highpass_hz, btype="highpass", fs=sr, output="sos")
    peak = peaking_eq_sos(preset.presence_hz, preset.presence_gain_db, preset.presence_q, sr)
    return np.vstack([hp, peak])


def _smooth(x: np.ndarray, attack_ms: float, release_ms: float, sr: int) -> np.ndarray:
    """One-pole envelope follower with separate attack and release times."""
    a_att = np.exp(-1.0 / (sr * attack_ms / 1000.0))
    a_rel = np.exp(-1.0 / (sr * release_ms / 1000.0))
    out = np.empty_like(x)
    env = 0.0
    for i, v in enumerate(x):
        coeff = a_att if v > env else a_rel
        env = coeff * env + (1.0 - coeff) * v
        out[i] = env
    return out


def compress(x: np.ndarray, preset: WhisperPreset, sr: int) -> np.ndarray:
    """Feed-forward compressor, linked across channels so the stereo image holds.

    Gain is computed on a control signal decimated to ~1 kHz, then
    interpolated back, which keeps the Python loop fast enough for prototyping.
    """
    mono_abs = np.max(np.abs(x), axis=1) if x.ndim == 2 else np.abs(x)
    step = max(1, sr // 1000)
    ctrl = mono_abs[: len(mono_abs) // step * step].reshape(-1, step).max(axis=1) if len(mono_abs) >= step else mono_abs
    ctrl_sr = sr / step
    env = _smooth(ctrl, preset.comp_attack_ms, preset.comp_release_ms, int(round(ctrl_sr)))
    level_db = lin_to_db(env)
    over = np.maximum(level_db - preset.comp_threshold_db, 0.0)
    gain_db = -over * (1.0 - 1.0 / preset.comp_ratio)
    t_ctrl = (np.arange(len(gain_db)) + 0.5) * step
    gain = db_to_lin(np.interp(np.arange(len(mono_abs)), t_ctrl, gain_db))
    return x * (gain[:, None] if x.ndim == 2 else gain)


def apply_cap(x: np.ndarray, cap_dbfs: float) -> np.ndarray:
    """Scale so the loudest peak sits exactly at the cap (never above it)."""
    peak = np.max(np.abs(x)) if x.size else 0.0
    if peak == 0.0:
        return x
    return x * (db_to_lin(cap_dbfs) / peak)


def process(x: np.ndarray, sr: int, preset: WhisperPreset | None = None) -> np.ndarray:
    """Run the whole whisper chain. `x` is float, shape (n,) or (n, channels)."""
    preset = preset or WhisperPreset()
    x = np.asarray(x, dtype=np.float64)
    sos = design_filters(preset, sr)
    y = signal.sosfilt(sos, x, axis=0)
    y = compress(y, preset, sr)
    return apply_cap(y, preset.cap_dbfs)


def frequency_response_db(preset: WhisperPreset, sr: int, freqs_hz: np.ndarray) -> np.ndarray:
    """Magnitude of the linear part of the chain at the given frequencies, in dB."""
    _, h = signal.sosfreqz(design_filters(preset, sr), worN=np.asarray(freqs_hz, dtype=float), fs=sr)
    return lin_to_db(h)
