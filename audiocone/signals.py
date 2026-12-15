"""Test sounds and WAV helpers."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile


def pink_noise(seconds: float, sr: int, seed: int = 0) -> np.ndarray:
    """Pink (1/f) noise, peak-normalised to 0.5. Good for steady meter readings."""
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    white = rng.standard_normal(n)
    # Paul Kellet's economy pink filter.
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    pink = signal.lfilter(b, a, white)
    return 0.5 * pink / np.max(np.abs(pink))


def read_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """Read a WAV as float64 in [-1, 1], shape (n, channels)."""
    sr, data = wavfile.read(str(path))
    if np.issubdtype(data.dtype, np.integer):
        data = data.astype(np.float64) / np.iinfo(data.dtype).max
    else:
        data = data.astype(np.float64)
    if data.ndim == 1:
        data = data[:, None]
    return data, sr


def write_wav(path: str | Path, x: np.ndarray, sr: int) -> None:
    """Write float audio as 16-bit PCM WAV."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(x, -1.0, 1.0)
    wavfile.write(str(path), sr, (pcm * 32767).astype(np.int16))


def to_stereo(x: np.ndarray) -> np.ndarray:
    if x.ndim == 1:
        x = x[:, None]
    return np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x
