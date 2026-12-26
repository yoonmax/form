# FORM web experience

The landing view uses a studio render and a timeline sampled from the soundtrack. The player starts on a user gesture. The 3D view loads on demand and uses a small procedural reflection studio. The model stays idle between interactions. A studio still and a downloadable GLB are available if WebGL fails.

## Run locally

Use Node.js 22.12 or later and npm. From this directory, install the locked dependencies with `npm ci`. Place the [1080p60 release](https://github.com/yoonmax/form/releases/latest) in `public/form.mp4`, then use `npm run dev`. This movie is distributed separately from the Git source.

To update the waveform and hover previews after changing the 35-second edit, run `npm run timeline` with FFmpeg on the path. This writes `src/peaks.json` and `public/frames.jpg`. The latter contains two seek previews per second. Deploy `dist/` after `npm run build` and use `npm run preview` to check the static build locally.

## Controls

- Watch the film or choose a starting point on the waveform. Use M to mute, the space bar to play or pause and Escape to leave the player.
- Drag the headphones to rotate. With the viewer focused, use the arrow keys to rotate, plus and minus to zoom and Home to reset. Select Exploded to see the assemblies.
- Open a process still to see it full size. Use left and right arrows to browse and Escape to close.

## Design and licenses

[Reframe Studio’s lighting studies](https://www.stashmedia.tv/bang-olufsen-beoplay-h95-pitch-film-by-reframe-studio/) informed the contrast between the dark film presentation and light inspection studio. The interface and illustrations are original. No reference media is included.

Manrope is self-hosted under the [SIL Open Font License](public/Manrope-OFL.txt). The production bundle includes Vite-generated dependency notices at `/licenses.txt` and the [React Three Fiber MIT license](public/react-three-fiber-LICENSE.txt) from its [upstream repository](https://github.com/pmndrs/react-three-fiber/blob/master/LICENSE).
