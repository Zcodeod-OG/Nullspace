# How to measure Audio cone

Goal: find out how much quieter whisper mode is for someone beside you, compared with how loud it
is for you. You need the laptop, a phone with a sound-meter (SPL) app, and a tape measure.

## Setup

1. Quiet room, no fans or music. Note the room's background level on the meter first; readings
   need to be at least 10 dB above it to count.
2. Laptop on a desk, lid at the same angle every time (MacBook Air speakers fire up near the hinge,
   so the lid angle changes the sound).
3. Mark two spots at ear height (about 40 cm above the desk):
   - **front**: 0.5 m straight in front of the screen.
   - **side**: 1.5 m to the side, level with the laptop (where a desk neighbour sits).
4. Turn off any macOS audio extras for the built-in speakers (Spatial Audio, Sound Enhancer if present).
5. Set the Mac volume to one level and **don't change it** during a session. Write it down.

## Run

1. `python -m audiocone make-test-files --speech speech.wav`
2. Play `test-sounds/pink-noise-off.wav` on loop. Hold the phone at the **front** spot, pointing at
   the laptop, and read the average dB (use the meter's "average" or "Leq" if it has one). Then the
   **side** spot.
3. Repeat with `test-sounds/pink-noise-whisper.wav`.
4. Do each reading three times. Add every reading to `readings.csv`:

```csv
condition,position,db
off,front,68.2
off,side,61.5
whisper,front,60.1
whisper,side,49.7
```

5. `python -m audiocone report readings.csv`

The **side drop** is front minus side. The **vs off** column is what whisper mode adds. Our target
for this step is at least **+6 dB**.

Also listen to `speech-whisper.wav` from the front seat: it must still be easy to understand.
Note your verdict next to the numbers.
