#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p delivery
zip -0q delivery/FORM-Remotion.zip edit/{package.json,package-lock.json,remotion.config.ts,eslint.config.mjs,tsconfig.json,README.md} edit/src/* edit/public/* web/public/Manrope-OFL.txt
zip -0qj delivery/FORM-stills.zip delivery/{hero,poster,macro,exploded}.png web/public/sound.webp
