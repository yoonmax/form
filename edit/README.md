# FORM timeline

Download the edit archive from [Releases](https://github.com/yoonmax/form/releases/latest) and extract it, or build the plates from the repository root using the main README. With the clips and font in this directory's public folder, run the following in this directory.

```sh
npm ci
npm run dev
```

Open **FORM** in Studio. The stage is 3840 × 2160 at 60 fps. **Lettering** isolates the editable typography. The main composition reads the dry picture passes and a 48 kHz stereo mix starting at zero. The first 988 frames and last 748 frames include handles that overlap the 420-frame particle sequence. Frame indices start at zero in the timeline and one in Blender.

```sh
npx remotion render FORM ../FORM-4K60.mp4 --crf=15 --jpeg-quality=98 --concurrency=2 --audio-bitrate=320k
```

The packaged dependencies are listed in package-lock.json. See the [Remotion license](https://www.remotion.dev/docs/license) before rendering. Manrope is included with its OFL notice in the edit download.
