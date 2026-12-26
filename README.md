# FORM

**Sound, refined.** A 35-second product film and interactive study of a fictional pair of wireless over-ear headphones.

[Watch the film and inspect the product](https://form-jade-psi.vercel.app) · [All downloads](https://github.com/yoonmax/form/releases/latest) · [4K60 master](https://github.com/yoonmax/form/releases/download/v1.1.0/FORM-4K60.mp4) · [1080p60 film](https://github.com/yoonmax/form/releases/download/v1.1.0/FORM-1080p60.mp4)

![FORM in dark studio](web/public/poster.webp)

A narrow light draws the first line. Follow it over the knit, along the titanium cup and through the mechanism. The camera slips between the cushion and the driver as its diaphragm resolves into a field of silver particles. Five mechanical contacts close the assembly in a warm studio.

[Storyboard and shot list](docs/direction.md) · [Recording and mix](audio/README.md) · [Pressure simulation](wave/README.md) · [Viewer controls](web/README.md) · [Asset register](ASSETS.md) · [Validation](docs/validation.md)

## Downloads

Both editions run at 60 fps for 35 seconds. The 3D scene, particle simulation and lettering are rendered at 60 fps from source. The original mix and shot timings are unchanged. The [30 fps release](https://github.com/yoonmax/form/releases/tag/v1.0.0) remains available.

| File | Contents |
|---|---|
| [FORM.blend](https://github.com/yoonmax/form/releases/download/v1.1.0/FORM.blend) | Editable product, 15 animated assemblies, materials, lights, camera and timeline markers |
| [Remotion project](https://github.com/yoonmax/form/releases/download/v1.1.0/FORM-Remotion.zip) | Ready-to-edit project with the three full-resolution video passes, mixed WAV, font and source. Extract and run npm ci and npm run dev in the edit directory |
| [Studio stills](https://github.com/yoonmax/form/releases/download/v1.1.0/FORM-stills.zip) | Four UHD product renders and the acoustic field study |
| [Viewer model](web/public/form.glb) | Lightweight GLB with the same assembly boundaries |
| [PCM mix](https://github.com/yoonmax/form/releases/download/v1.1.0/form.wav) | Stereo, 48 kHz |

## Run the showcase

Use Node 22.13 or newer, npm and the 1080p60 film from the release. Serve the app over HTTP so the browser can stream the movie and load the model.

```sh
cd web
npm ci
curl -fL https://github.com/yoonmax/form/releases/download/v1.1.0/FORM-1080p60.mp4 -o public/form.mp4
npm run dev
```

Build with `npm run build` and serve `web/dist`. The deployed site includes its own film and does not rely on GitHub streaming. For a CLI deployment, run `vercel deploy --prod` inside the web directory with the movie present.

## Rebuild the film

The reference production used Blender 5.3, Apple silicon with Metal, Apple command-line developer tools, FFmpeg with libx264, Python 3, uv and Node. Use the edit archive above to skip the Mac-specific rendering stage.

Run the commands below from the repository root.

```sh
npm ci --prefix web
npm ci --prefix edit
uv run audio/mix.py
bash wave/render.sh
bash blender/render.sh
bash edit/media.sh
bash edit/titles.sh
bash edit/master.sh
python3 edit/check.py
bash edit/archive.sh
```

1. The mix prints a bass envelope. The particle renderer reads it and evaluates the field at 60 fps for 420 frames.
2. Blender builds the model and camera move, exports the GLB and saves the animated scene to `delivery/FORM.blend`. The native renderer reads evaluated Blender triangles, surface properties, area lights, transforms and aperture settings from temporary buffers. It integrates 16 shutter and lens samples per frame, then resolves occlusion and tone maps the result. The stills use 32 samples.
3. The [Remotion timeline](edit/README.md) places the two product clips, acoustic field, editable type and stereo mix on one clock. The release pipeline renders the two transparent typography passages in Remotion and conforms the same overlaps in FFmpeg to avoid a JPEG round trip. It writes the UHD master and Lanczos-downsampled web film to `delivery/`, then regenerates the interactive seek previews.
4. For a standalone Cycles lighting test run `mkdir -p tmp && WIDTH=960 SPP=8 TEST="181 403 757 959 1999" blender -b --python-exit-code 1 -P blender/film.py`. Set `CPU=1` to skip Metal device selection. Cycles gives an alternative path-traced interpretation of the lighting. The particle sequence and typography are separate passes, so the Blender timeline alone holds on the diaphragm during the particle shot.

![Exploded headphones](web/public/exploded.webp)
