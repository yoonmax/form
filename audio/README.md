# FORM · Film soundtrack

Run `uv run audio/mix.py` from the repository root. The script declares its Python dependencies inline. For a manual environment use Python 3.13 with NumPy 2.5.2 and SciPy 1.18.1, then run `python3 audio/mix.py`.

The script prints the stereo mix to `audio/form.wav` and writes the bass envelope used by the acoustic scene to `audio/envelope.txt`. Lay the WAV at time zero with unity gain and no crossfade. For web video, use AAC stereo at 256 kb/s or higher. For a standalone listening copy, run `ffmpeg -i audio/form.wav -codec:a libmp3lame -q:a 2 audio/form.mp3`.

## Source recordings

All three 48 kHz stereo WAVs were generated expressly for this film with the Sound plugin. The project includes the dry sources to reproduce the mix without any remote generation. No stock music, sampled commercial recordings or third-party Foley libraries are used. No separate redistribution license is granted here.

| Asset | Length | Purpose |
| --- | ---: | --- |
| `src/score.wav` | 35 s | Original instrumental cue with mallets, breathing chords and a subdued bass line |
| `src/mechanism.wav` | 9 s | Button presses, sliding metal catches and a damped magnetic closure |
| `src/texture.wav` | 9 s | Woven material, soft cushion handling and moving fabric |

## Picture synchronization

| Film time | Treatment |
| --- | --- |
| 0–4 s | Reversed upper partials from the final chord move across the stereo field. The first catch lands at 0.83 s. |
| 4–9 s | A mallet chord reveals the surface. The weave comes forward near 6 s, followed by a hinge click at 7.50 s. |
| 9–16 s | A release and six progressively lighter detents give the separating pieces a sense of scale. Slowing the fabric creates the air movement. |
| 16–23 s | Fourteen half-second accents shape the bass. A low-passed magnetic catch adds weight and grains of cloth supply the top end. |
| 23–29 s | Five increasingly heavy contacts land at 24.5, 25.5, 26.5, 27.5 and 28.5 s. Each combines a sharply timed tick and a cushioned body. |
| 29–35 s | A full chord at 29 s resolves to its own upper partials played at half speed near 32 s. The room decays through the title hold. |

The low frequencies are centered for mono translation. A short room preserves the clicks while a separate diffuse return extends the glassy material. Both use a fixed seed. The amplitude trace contains 210 normalized RMS values, sampled at 30 fps from the mixed signal below 185 Hz. Row one starts at 16 s.

The reference mix measures 35.000 s, 1,680,000 samples per channel, 48 kHz, stereo PCM16, −16.4 LUFS integrated and −1.3 dBTP. To check a rebuild, run `ffmpeg -i audio/form.wav -af ebur128=peak=true -f null -`.
