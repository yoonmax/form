import {useCallback, useEffect, useRef, useState} from 'react'
import type {PointerEvent, RefObject} from 'react'
import {Icon} from './Artwork'
import peaks from './peaks.json'

const length = 35
const stamp = (value: number) => '00:' + String(Math.floor(value)).padStart(2, '0')

function Timeline({playing, active, play, time, seek, film}: {
  film: RefObject<HTMLVideoElement | null>
  playing: boolean
  active: boolean
  play: (time: number) => void
  time: number
  seek: (time: number) => void
}) {
  const box = useRef<HTMLDivElement>(null)
  const elapsed = useRef<HTMLDivElement>(null)
  const cursor = useRef<HTMLDivElement>(null)
  const [preview, setPreview] = useState<number>()
  const [track, setTrack] = useState('')
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => {
      const count = Math.max(1, Math.min(peaks.length, Math.floor(entry.contentRect.width / 4)))
      const bars = Array.from({length: count}, (_, i) => {
        const part = peaks.slice(i * peaks.length / count, (i + 1) * peaks.length / count)
        const height = 1.5 + .18 * Math.max(0, ...part)
        return 'M' + ((i + .5) / count) * 1000 + ' ' + (22 + height) + 'v-' + (height * 2)
      })
      setTrack(bars.join(' '))
    })
    observer.observe(box.current!)
    return () => observer.disconnect()
  }, [])

  // Keep the playhead on the media clock. React only needs the coarser
  // timeupdate events for the printed time and the accessible range control.
  useEffect(() => {
    if (!playing) return
    let frame = 0
    const draw = () => {
      const percent = 100 * film.current!.currentTime / length
      cursor.current!.style.transform = 'translateX(' + percent + '%)'
      elapsed.current!.style.clipPath = 'inset(0 ' + (100 - percent) + '% 0 0)'
      frame = requestAnimationFrame(draw)
    }
    draw()
    return () => cancelAnimationFrame(frame)
  }, [film, playing])

  const hover = (event: PointerEvent) => {
    const {left, width} = box.current!.getBoundingClientRect()
    setPreview(Math.min(1, Math.max(0, (event.clientX - left) / width)))
  }
  const frame = Math.min(69, Math.floor((preview || 0) * 70))
  const wave = <svg viewBox="0 0 1000 44" preserveAspectRatio="none" aria-hidden="true">
    <path d={track} vectorEffect="non-scaling-stroke" stroke="currentColor" strokeWidth="1.5" />
  </svg>

  return (
    <div className="timeline" ref={box} onPointerMove={hover} onPointerDown={hover}
      onPointerLeave={() => setPreview(undefined)} onPointerUp={e => { if (e.pointerType === 'touch') setPreview(undefined) }}>
      <div className="future">{wave}</div>
      <div className="past" ref={elapsed} style={{clipPath: 'inset(0 ' + (100 - time / length * 100) + '% 0 0)'}}>{wave}</div>
      <div className="head" ref={cursor} style={{transform: 'translateX(' + time / length * 100 + '%)'}}><i className="cursor"/></div>
      {preview !== undefined && <>
        <i className="cursor preview-cursor" style={{left: preview * 100 + '%'}}/>
        <div className="preview" style={{left: preview * 100 + '%', backgroundPosition:
          (frame % 10 / 9 * 100) + '% ' + (Math.floor(frame / 10) / 6 * 100) + '%'}}>
          <span>{stamp(preview * length)}</span>
        </div>
      </>}
      <input type="range" min="0" max={length} step=".1" value={time} aria-label="Seek through film"
        aria-valuetext={stamp(time)}
        onChange={event => {
          const value = Number(event.currentTarget.value)
          if (active) seek(value)
          else play(value)
        }}/>
    </div>
  )
}

export default function Film({active, onActive, muted, toggleSound}: {
  active: boolean
  onActive: (show: boolean) => void
  muted: boolean
  toggleSound: () => void
}) {
  const film = useRef<HTMLVideoElement>(null)
  const playButton = useRef<HTMLButtonElement>(null)
  const stage = useRef<HTMLDivElement>(null)
  const [playing, setPlaying] = useState(false)
  const [loading, setLoading] = useState(false)
  const [failed, setFailed] = useState(false)
  const [idle, setIdle] = useState(false)
  const [full, setFull] = useState(false)
  const [time, setTime] = useState(0)
  const timer = useRef<number | undefined>(undefined)
  const awake = useCallback(() => {
    window.clearTimeout(timer.current)
    setIdle(false)
    timer.current = window.setTimeout(() => setIdle(true), 2200)
  }, [])

  const seek = useCallback((t: number) => {
    film.current!.currentTime = Math.max(0, Math.min(length, t))
    setTime(film.current!.currentTime)
  }, [])
  const play = useCallback((t: number) => {
    const video = film.current!
    if (!active) {
      window.scrollTo({top: 0, behavior: 'instant'})
      onActive(true)
      setFailed(false)
      setLoading(video.readyState < 2)
      if (video.error) video.load()
    }
    awake()
    seek(t)
    void video.play().catch(error => {
      if (error.name === 'NotSupportedError') setFailed(true)
      else if (error.name !== 'AbortError') setLoading(false)
    })
  }, [active, awake, onActive, seek])
  const toggle = useCallback(() => {
    const video = film.current!
    if (video.paused) play(video.ended ? 0 : video.currentTime)
    else video.pause()
    awake()
  }, [awake, play])
  const close = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen()
    film.current!.pause()
    seek(0)
    onActive(false)
    setLoading(false)
    window.requestAnimationFrame(() => playButton.current?.focus({preventScroll: true}))
  }, [onActive, seek])
  const fullscreen = () => {
    if (!active) play(0)
    if (document.fullscreenElement) void document.exitFullscreen()
    else if (document.fullscreenEnabled) void stage.current?.requestFullscreen().catch(() => {})
    else {
      const player = film.current as HTMLVideoElement & {webkitEnterFullscreen?: () => void}
      const enter = () => player.webkitEnterFullscreen?.()
      if (player.readyState >= 2) enter()
      else player.addEventListener('canplay', enter, {once: true})
    }
  }

  useEffect(() => {
    if (active) stage.current?.focus({preventScroll: true})
    const update = () => setFull(!!document.fullscreenElement)
    const key = (event: KeyboardEvent) => {
      if (!active) return
      awake()
      if (event.key === 'Escape') close()
      if (event.key === ' ' && !(event.target instanceof HTMLButtonElement)) {
        event.preventDefault()
        toggle()
      }
      if (event.target instanceof HTMLInputElement) return
      if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
        event.preventDefault()
        seek(film.current!.currentTime + (event.key === 'ArrowRight' ? 3 : -3))
      }
      if (event.key.toLowerCase() === 'm') toggleSound()
    }
    document.addEventListener('fullscreenchange', update)
    document.addEventListener('keydown', key)
    return () => {
      window.clearTimeout(timer.current)
      document.removeEventListener('fullscreenchange', update)
      document.removeEventListener('keydown', key)
    }
  }, [active, awake, close, seek, toggle, toggleSound])

  return (
    <section id="film" aria-label="Film">
      <img className="poster" src="/poster.webp" fetchPriority="high" alt="FORM wireless over-ear headphones in a dark studio"/>
      <div className="intro" inert={active}>
        <h1>Sound,<br/> refined.</h1>
        <button className="watch" ref={playButton} onClick={() => play(0)}>
          <span className="disc"><Icon name="play" size={23}/></span>Watch film
        </button>
      </div>
      <div ref={stage} tabIndex={-1} role={active ? "dialog" : undefined} aria-modal={active || undefined} aria-label={active ? "FORM film" : undefined}
        className={'stage' + (active ? ' screening' : '') + (idle && playing ? ' idle' : '')}
        onPointerMove={active ? awake : undefined} onPointerDown={active ? awake : undefined} onFocus={active ? awake : undefined}>
        <video ref={film} src="/form.mp4" preload="none" playsInline muted={muted} aria-label="FORM — Sound, refined."
          onClick={toggle} onTimeUpdate={e => setTime(e.currentTarget.currentTime)}
          onPlaying={() => {setPlaying(true); setLoading(false); awake()}}
          onPause={() => {setPlaying(false); setLoading(false)}}
          onError={() => setFailed(true)} onWaiting={() => setLoading(true)}
          onCanPlay={() => setLoading(false)} onEnded={close}/>
        {active && <>
          <button aria-label="Close film" className="disc exit" onClick={close}><Icon name="close"/></button>
          {failed
            ? <p className="notice" role="alert">Film unavailable. <a href="https://github.com/yoonmax/form/releases/latest">Open downloads</a></p>
            : loading ? <p role="status" className="notice">Loading film…</p>
            : !playing && <button className="disc resume" aria-label="Resume film" onClick={toggle}><Icon name="play"/></button>}
        </>}
        <div className="transport">
          {active && <button aria-label={playing ? 'Pause' : 'Play'} onClick={toggle}>
            <Icon name={playing ? 'pause' : 'play'} />
          </button>}
          <span className="elapsed">{stamp(time)}</span>
          <Timeline film={film} time={time} active={active} playing={playing} play={play} seek={seek}/>
          <span>{stamp(length)}</span>
          {active && <button aria-label={muted ? 'Unmute' : 'Mute'} onClick={toggleSound}>
            <Icon name={muted ? 'muted' : 'volume'}/>
          </button>}
          <button className="fullscreen" aria-label={full ? 'Exit fullscreen' : 'Watch fullscreen'} onClick={fullscreen}>
            <Icon name={full ? 'shrink' : 'expand'} size={24}/>
          </button>
        </div>
      </div>
    </section>
  )
}
