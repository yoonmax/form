# Production checks

## Assembly

The Blender scene uses X across the cups, negative Y toward the camera and Z up. The glTF exporter converts the model to Y up. Both the film and the viewer group the meshes into twelve ear and hinge assemblies plus three layers in the arch. The film uses the driver normal as the axis of travel, so the cups retain their cant during separation.

The table reports sampled world-space X displacement from the right cup's assembled position in millimetres. Vertical motion is shown separately for the hinge. Rounded values come from the evaluated animation in the renderer input. The left cup mirrors the X values.

| Film time | Cover | Chassis | Pad | Driver | Board | Hinge lift |
|---|---:|---:|---:|---:|---:|---:|
| 12.5 s | 121.2 | 53.2 | −29.6 | 17.7 | 84.8 | 21 |
| 24.5 s | 110.0 | 42.0 | 14.0 | 14.0 | 73.5 | 21 |
| 25.5 s | 61.4 | 0 | 0 | 0 | 24.9 | 21 |
| 26.5 s | 28.8 | 0 | 0 | 0 | 0 | 21 |
| 27.5 s | 0 | 0 | 0 | 0 | 0 | 16.6 |
| 28.5 s | 0 | 0 | 0 | 0 | 0 | 0 |

## Review procedure

- Check a low-resolution preview of the full camera path. The first pass clipped the exploded arch and entered the acoustic driver through the pad. The final camera approaches from the gap between the two assemblies.
- Check the 4K geometry against the macro lenses. The shell gasket has an open center so the electronics can pass through. The cover vents sit against the angled shell. The shutter closes at camera cuts and for the static portfolio images.
- Check the mix with FFmpeg's ebur128 meter and use the bass envelope to regenerate the pressure surface. The five closure transients correspond to the final five rows above.
- Run `python3 edit/check.py` from the project root after mastering. It decodes picture and sound, checks duration, channel count, frame count and color metadata, and identifies unusual changes outside the intended cuts. Inspect `tmp/review.jpg` for composition and transitions.
- On both wide and narrow screens, start the movie, scrub to the particle passage, toggle mute and exit. Rotate the model, open the exploded view, change finish, reset and open a gallery image. Try the fallback by disabling WebGL.

## Native 60 fps render

The Blender animation evaluates the camera, lighting and assemblies at each 1/60-second step. The renderer samples the shutter and aperture 16 times per frame. The particle pass evaluates its own camera and 378,971 grains at 14 shutter samples per frame. The 30 Hz bass curve remains tied to the original 48 kHz WAV.

- Reopening the saved scene confirmed 3840 × 2160 at 60 fps from Blender frames 1 through 2,100. Camera and lens values matched the original animation at each tenth of a second.
- The two Remotion title ranges contain 466 transparent frames. All 233 frames at shared timestamps matched the original PNGs byte for byte. The additional samples follow the same easing curves.
- Raw particle frames 118 through 125 matched an independent sequential render byte for byte.
- The opening and return passes contain 988 and 748 frames. Each shares a 28-frame dissolve with the 420-frame pressure field. The edit runs for 988 + 420 + 748 − 56 = 2,100 frames.

## Release checks

| Output | Dimensions | Frame count | Video rate | Audio |
|---|---|---|---|---|
| UHD | 3840 × 2160 | 2,100 | 68.6 Mb/s | 48 kHz stereo |
| Web | 1920 × 1080 | 2,100 | 16.9 Mb/s | 48 kHz stereo |

FFprobe reported 60/1 for both the nominal and average frame rates. Each H.264 file decoded through 35 seconds, with every presentation timestamp spaced exactly 1/60 second apart. Both start on black. The fastest moves outside the hard cuts are into and out of the driver, around frames 911 and 1,420.

The motion check compares consecutive grayscale frames downsampled to 128 × 72. It found no repeated frames between frames 241 and 2,038. The median changes in the two alternating sets of frame pairs were 1.727 and 1.726 luma levels in the master, and 1.733 and 1.753 in the web film. Visual checks at matching timestamps covered the material details, exploded view, particles, return and final lettering.

The encoded AAC payloads match the original release byte for byte. The mix measures −16.4 LUFS integrated and −1.3 dB true peak.

## Production browser

A fresh Chrome session opened [the public showcase](https://form-jade-psi.vercel.app) without authentication. The film reported a duration of 35 seconds and 1920 × 1080 decoded dimensions. Seeking through the waveform reached the particle passage. At a 390 × 844 viewport the model, exploded arrangement, Glacier finish, still gallery, film and keyboard seek worked with no horizontal scrolling. The browser reported no runtime errors and one dependency warning about Three.Clock in the renderer.
