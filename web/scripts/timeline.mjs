// The visual scrubber uses the actual mix. Store tiny envelope and seek previews
// so the landing page never has to request or decode the movie before a gesture.
import {execFileSync} from 'node:child_process'
import {writeFileSync} from 'node:fs'

const ffmpeg = (...args) => execFileSync('ffmpeg', ['-loglevel', 'error', '-nostdin', ...args])
const movie = 'public/form.mp4'
const pcm = ffmpeg('-i', movie, '-vn', '-ac', '1', '-ar', '12000', '-f', 's16le', '-')
const samples = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length / 2)
const bins = 480
const energy = Array.from({length: bins}, (_, i) => {
  const block = samples.subarray(i * samples.length / bins, (i + 1) * samples.length / bins)
  const sum = block.reduce((v, sample) => v + sample * sample, 0)
  return Math.sqrt(sum / block.length)
})
const max = Math.max(1, ...energy)
const peaks = energy.map(x => Math.round(100 * (x / max) ** .68))
writeFileSync('src/peaks.json', JSON.stringify(peaks) + '\n')
ffmpeg('-y', '-i', movie, '-vf', 'fps=2,scale=240:135,tile=10x7', '-frames:v', '1', '-q:v', '4', 'public/frames.jpg')
