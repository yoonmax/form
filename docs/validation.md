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

## Release checks

| Output | Dimensions | Frame count | Video rate | Audio |
|---|---|---|---|---|
| UHD | 3840 × 2160 | 1,050 | 59.4 Mb/s | 48 kHz stereo |
| Web | 1920 × 1080 | 1,050 | 13.9 Mb/s | 48 kHz stereo |

Both H.264 files decoded through 35 seconds at 30 fps. The first frame measured zero in the grayscale check. The largest adjacent changes outside the macro cuts occurred at the fast turns into and out of the driver, around frames 459 and 708. The engineering line enters after the headband clears the text area. The AAC mix measured −16.4 LUFS integrated and −1.3 dB true peak.

## Production browser

A fresh Chrome session opened [the public showcase](https://form-jade-psi.vercel.app) without authentication. The film reported a duration of 35 seconds and 1920 × 1080 decoded dimensions. Seeking through the waveform reached the particle passage. At a 390 × 844 viewport the model, exploded arrangement, Glacier finish, still gallery, film and keyboard seek worked with no horizontal scrolling. The browser reported no runtime errors and one dependency warning about Three.Clock in the renderer.
