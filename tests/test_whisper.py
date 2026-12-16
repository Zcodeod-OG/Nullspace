import numpy as np
import pytest

from audiocone import measure, signals, whisper

SR = 48000


def tone(freq, seconds=1.0, amp=0.1):
    t = np.arange(int(seconds * SR)) / SR
    return amp * np.sin(2 * np.pi * freq * t)


def test_filters_cut_bass_and_boost_presence():
    preset = whisper.WhisperPreset()
    db = whisper.frequency_response_db(preset, SR, np.array([100.0, 1000.0, 3000.0]))
    assert db[0] < -30  # bass at 100 Hz is removed
    assert abs(db[1]) < 3  # mids roughly untouched
    assert db[2] == pytest.approx(preset.presence_gain_db, abs=1.0)


def test_output_never_exceeds_cap():
    x = signals.to_stereo(signals.pink_noise(2.0, SR))
    y = whisper.process(x, SR)
    assert y.shape == x.shape
    assert np.max(np.abs(y)) <= whisper.db_to_lin(whisper.WhisperPreset().cap_dbfs) + 1e-9


def test_compression_narrows_dynamics():
    quiet, loud = tone(1000, amp=0.01), tone(1000, amp=0.5)
    preset = whisper.WhisperPreset()
    yq = whisper.compress(quiet, preset, SR)[SR // 2 :]
    yl = whisper.compress(loud, preset, SR)[SR // 2 :]
    in_range = whisper.lin_to_db(0.5) - whisper.lin_to_db(0.01)
    out_range = whisper.lin_to_db(np.max(np.abs(yl))) - whisper.lin_to_db(np.max(np.abs(yq)))
    assert out_range < in_range - 10


def test_silence_stays_silent():
    y = whisper.process(np.zeros((SR, 2)), SR)
    assert not np.any(y)


def test_report_side_drop(tmp_path):
    csv = tmp_path / "r.csv"
    csv.write_text("condition,position,db\noff,front,70\noff,side,64\nwhisper,front,62\nwhisper,side,50\nwhisper,side,52\n")
    results = {r.condition: r for r in measure.summarise(measure.load_readings(csv))}
    assert results["off"].side_drop_db == 6
    assert results["whisper"].side_drop_db == 11
    text = measure.report(list(results.values()))
    assert "+5.0" in text


def test_report_requires_both_positions(tmp_path):
    csv = tmp_path / "r.csv"
    csv.write_text("condition,position,db\noff,front,70\n")
    with pytest.raises(ValueError):
        measure.summarise(measure.load_readings(csv))
