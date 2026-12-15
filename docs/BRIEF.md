# Personal Audio Cone

> Open-office privacy without headphones, using phase-tuned laptop speakers plus AI that adapts when people are nearby.

This README is the full brief. You shouldn't need any other context to start building. **The research in section 4 has already been verified, so don't re-derive it.**

---

## 1. Pitch
Get open-office privacy without headphones. Tune the laptop's two built-in speakers so that sound is loudest for the person in front of the screen and quieter for people beside them.

## 2. Problem
Laptop audio leaks to everyone nearby: calls, videos, voice notes. Today the only fix is headphones, which are uncomfortable for long sessions, isolate the wearer and are easy to forget.

## 3. Core idea
- **Phase-shifted dual-speaker signals.** Drive the left and right speakers with filtered, phase-adjusted signals to form a narrow cone toward the front, with partial cancellation off to the sides.
- **Presence-aware AI.** Use the built-in mic to detect nearby people, for example nearby voices picked up by voice activity detection. Adapt in real time: tighten the EQ, lower the volume cap and switch presets when someone is close.

## 4. Verified research (do not re-derive)
- **Physics limit.** Holosonics says the directivity of any ordinary loudspeaker is limited by the size of the source compared with the wavelength. No amount of phasing overcomes that.
- **Bass is uncontrollable.** Two speakers 15–30 cm apart can't control direction below about **1.4 kHz**.
- **Out-of-phase playback works backwards.** It cancels in **front**, where the listener sits, and pushes sound **sideways**. Naive antiphase is the opposite of what we want.
- **Big arrays barely do it.** A **60-speaker** array (Coleman et al., JASA 2014) achieved only **11–21 dB** of contrast in a real room.
- **Car headrests:** **12.4 dB** with 4 speakers, and about 8.5 dB with 2.
- **Realistic software-only targets:**
  - Phased stereo gives **0–5 dB**.
  - **Whisper-mode EQ** gives **6–12 dB**: cut below 300 Hz, boost 2–4 kHz, add compression and cap the volume.
- Listeners need roughly 10–30 dB of contrast before leaked audio stops bothering them (about 20 dB preferred). **Software alone will not make this truly private.**

## 5. Build order
1. **Weekend: whisper EQ preset**
   - Build the preset: high-pass around 300 Hz, presence boost at 2–4 kHz, compression and a volume cap.
   - Measure with a phone sound-meter app at **0.5 m in front** and **1.5 m to the side**, with and without the preset.
   - Record the side-minus-front difference in dB.
2. **1–2 weeks: phase-shift go or no-go test**
   - Implement per-speaker delay, phase and filter control, which is a fixed-head crosstalk or contrast filter.
   - Expect a few dB at most. **Log everything**: filter params, frequency band, positions and dB readings.
   - Go only if it adds measurable side attenuation on top of whisper mode.
3. **Later: ultrasonic hardware prototype**
   - Only if real privacy is required, using a parametric or ultrasonic emitter of the Audfly/Lenovo kind.
   - Out of scope for v1.

## 6. Stack
- **Language:** Python for prototyping, or Swift/Obj-C for a native macOS app.
- **Audio I/O:** Core Audio / AVAudioEngine. You need per-channel processing on the built-in output.
- **DSP:** numpy and scipy (filter design, FIR/IIR, delays, compression). Port to Accelerate/vDSP for native.
- **Presence detection:** WebRTC VAD (voice activity detection) on the mic input. Treat off-axis voices as a "people nearby" signal.
- **Measurement:** a phone SPL (sound level) app to start. Later, a calibrated USB measurement mic and a logging script.

## 7. Success metrics
- **Side dB drop:** the level difference at 1.5 m to the side compared with 0.5 m in front, preset on versus off.
- **ASR word error rate on side audio:** record at the side position and transcribe with an automatic speech recognizer (for example Whisper). A higher error rate means more privacy.
- **Bystander-follow test:** can a person seated beside the laptop follow the content? Score comprehension.

## 8. Non-goals
- **Never** market this as truly private.
- **No** ultrasonic hardware in v1.
- **No** software-only claims above **12 dB**.

## 9. Open questions
- Does AVAudioEngine give independent per-speaker phase and delay control on MacBook built-in speakers, or does macOS's own speaker processing interfere?
- Which sample rates and buffer sizes are feasible for real-time filtering without audible latency or glitches?

## 10. Links
- Holosonics, "Fundamental Limitations of Loudspeaker Directivity": https://www.holosonics.com/fundamental-limitations-of-loudspeaker-directivity
- Coleman, Jackson et al., JASA 2014 (preprint): https://personalpages.surrey.ac.uk/p.jackson/pub/jasa14/ColemanJacksonEtAl_JASA14b_preprint.pdf
- Car headrest personal sound zones, MDPI Acoustics: https://www.mdpi.com/2624-599X/8/3/52
- Audfly and Lenovo directional sound, CES 2025 (hardware path): https://audioxpress.com/news/audfly-and-lenovo-introduce-advanced-directional-sound-integration-at-ces-2025
- Full research notes: `../laptop-personal-audio-cone.md`
