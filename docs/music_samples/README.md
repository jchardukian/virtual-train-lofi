# Original music samples (made 2026-12-13)

These were made with ACE-Step 1.5, a free and open model that runs on our own processor (no graphics card). It cost nothing, and no paid service was used. **Please listen before anything else happens: this is the quality gate.**

| File | Concept | Key and tempo | Instruments asked for |
|---|---|---|---|
| `01_golden_hour_express.mp3` | Sunny golden-hour train ride | D major, 84 BPM | Clean electric guitar lead, Rhodes, boom bap drums, warm bass |
| `02_midnight_in_tokyo.mp3` | Late-night city lights, cozy (not dark) | F major, 76 BPM | Jazzy electric guitar, Rhodes, soft drums, light vinyl texture |
| `03_alpine_express.mp3` | Fresh morning in the mountains | G major, 88 BPM | Fingerpicked nylon guitar, soft piano, shuffled drums, upright bass |

## Mastering
- Loudness is −14 LUFS integrated and −1 dBTP true peak, which is the streaming-service standard.
- 1.5 s fade in and 5 s fade out.
- 44.1 kHz / 16-bit WAV masters are kept outside the repo. The files here are 320 kbps MP3 copies.

## Automatic checks (two takes of each concept; the cleaner take was kept)
- No clipping and no silent gaps.
- Each sample is 2:30 long.
- Click counts are low on 03 only:
  - 03 measured 8.6/s, under the stream pool's limit of 10/s.
  - 01 and 02 measured 45–80/s. That may be the hi-hats and the "vinyl texture" that was asked for, or real crackle. Listen for it, since you have rejected crackle before.
- How similar the samples sound to each other, on a 0–1 scale:
  - 01 vs 02: 0.94. Same style family, not copies.
  - The other pairs score 0.82–0.90 against each other and against our existing songs.
- **I cannot judge melody, catchiness or "AI artifacts" by ear.** The audio-tagging model I use rates every lo-fi track as high quality, so it cannot separate good from mediocre.

## Compared with the ElevenLabs "golden guitar" songs
The ElevenLabs songs carry noticeably more high-frequency detail. 95% of their energy sits below about 5.8 kHz, against about 1–2.5 kHz for these samples. These samples will probably sound warmer but duller.

If they don't meet the bar, the next step is ElevenLabs Music on the plan you already pay for. That needs your OK to use credits: about 2,700 credits per 3-minute song.

## Provenance
- **Model:** ACE-Step 1.5, the `acestep-v15-turbo` weights from Hugging Face `ACE-Step/Ace-Step1.5`. The licence is MIT, and the model card states the outputs may be used commercially and that it was trained on licensed data.
- **Settings:** 8 steps, instrumental, no language model.
- **Seeds:** 1101 (01), 2219 (02), 3303 (03).
- **Prompts:** exact prompts and seeds in `data/music/originals/*.json`; generator script `pipeline/acestep_gen.py`.
