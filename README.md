# Audio cone (Nullspace)

Laptop audio that leaks less to the people beside you, without headphones.

This is the first prototype: **whisper mode**, a sound preset that cuts bass, lifts speech clarity,
compresses peaks and caps the volume. Software alone gives roughly 6 to 12 dB less sound at the
side, not true privacy. The full brief and research are in [docs/BRIEF.md](docs/BRIEF.md).

## Setup (Mac)

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

## Use

```sh
# Make a speech sample with the Mac's built-in voice (optional)
say -o speech.wav --data-format=LEI16@48000 "The quarterly numbers look strong, and we should share them with the team on Thursday."

# Write off and whisper versions of pink noise (and speech, if given)
python -m audiocone make-test-files --speech speech.wav

# Apply whisper mode to any WAV
python -m audiocone process input.wav output.wav

# Summarise your sound-meter readings
python -m audiocone report readings.csv
```

How to take the measurements: [docs/MEASURING.md](docs/MEASURING.md).
