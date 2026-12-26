import {Component, Suspense, lazy, useCallback, useEffect, useRef, useState} from 'react'
import type {ReactNode, PointerEvent} from 'react'
import {Icon} from './Artwork'

const Model = lazy(() => import('./Model'))
const finishes = [
  {name: 'Titanium', color: '#b1b0ae'},
  {name: 'Graphite', color: '#45494e'},
  {name: 'Glacier', color: '#758eaa'},
]
const home = {yaw: -.59, pitch: .14, zoom: 1}
export type Target = typeof home & {split: number, color: string}

class Boundary extends Component<{error: () => void, children: ReactNode}> {
  state = {failed: false}
  static getDerivedStateFromError() {return {failed: true}}
  componentDidCatch() {this.props.error()}
  render() {return this.state.failed ? null : this.props.children}
}

export default function Viewer() {
  const box = useRef<HTMLElement>(null)
  const [load, setLoad] = useState(false)
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading')
  const [finish, setFinish] = useState(0)
  const [split, setSplit] = useState(false)
  const [zoom, setZoom] = useState(1)
  const [moved, setMoved] = useState(false)
  const target = useRef<Target>({...home, split: 0, color: finishes[0].color})
  const redraw = useRef(() => {})
  const last = useRef<{id: number, x: number, y: number} | null>(null)
  const ready = useCallback(() => setStatus('ready'), [])
  const error = useCallback(() => setStatus('error'), [])

  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return
      observer.disconnect()
      if (typeof WebGL2RenderingContext === 'undefined') error()
      else setLoad(true)
    }, {rootMargin: '0px 0px -2px 0px'})
    observer.observe(box.current!)
    return () => observer.disconnect()
  }, [error])

  const orbit = (x: number, y: number) => {
    const t = target.current
    t.yaw += x
    t.pitch = Math.max(-1.5, Math.min(1.5, t.pitch + y))
    setMoved(true)
    redraw.current()
  }
  const drag = (event: PointerEvent<HTMLDivElement>) => {
    const from = last.current
    if (!from || from.id !== event.pointerId) return
    const scale = 5.5 / Math.min(event.currentTarget.clientWidth, 800)
    orbit((event.clientX - from.x) * scale, (event.clientY - from.y) * scale)
    from.x = event.clientX
    from.y = event.clientY
  }
  const adjust = (delta: number) => {
    const next = Math.max(.7, Math.min(2.2, Math.round((target.current.zoom + delta) * 10) / 10))
    target.current.zoom = next
    setZoom(next)
    redraw.current()
  }
  const reset = (separate: boolean) => {
    const t = target.current
    const angle = separate ? -.42 : home.yaw
    // Return along the shortest arc, even after several full turns.
    t.yaw = angle + Math.round((t.yaw - angle) / (Math.PI * 2)) * (Math.PI * 2)
    t.pitch = separate ? .18 : home.pitch
    t.zoom = 1
    t.split = Number(separate)
    setSplit(separate)
    setZoom(1)
    redraw.current()
  }
  return (
    <section id="viewer" ref={box} aria-label="Interactive 3D viewer" className={'viewer ' + status}>
      {status !== 'ready' && <>
        <img loading="lazy" className="still" alt="FORM headphones in the warm studio" src="/hero.webp"/>
        <div className="message" role="status">{status === 'error'
          ? <>Showing the studio render. <a href="/form.glb" download>Download the 3D model</a></>
          : 'Loading the 3D model…'}</div>
      </>}
      {load && status !== 'error' && <div className="orbit" tabIndex={0} role="group"
        aria-label="Rotate headphones by dragging or using the arrow keys. Use plus and minus to zoom."
        onPointerDown={event => {
          if (!event.isPrimary) return
          last.current = {id: event.pointerId, x: event.clientX, y: event.clientY}
          event.currentTarget.setPointerCapture(event.pointerId)
        }} onPointerMove={drag} onLostPointerCapture={() => {last.current = null}}
        onKeyDown={event => {
          const key = event.key
          if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '=', '-', 'Home'].includes(key)) return
          event.preventDefault()
          if (key === 'Home') reset(false)
          else if (['+', '=', '-'].includes(key)) adjust(key === '-' ? -.3 : .3)
          else orbit(key === 'ArrowLeft' ? -.28 : key === 'ArrowRight' ? .28 : 0,
            key === 'ArrowUp' ? -.2 : key === 'ArrowDown' ? .2 : 0)
        }}>
        <Boundary error={error}>
          <Suspense fallback={null}>
            <Model target={target.current} ready={ready} error={error} redraw={redraw}/>
          </Suspense>
        </Boundary>
      </div>}
      {status === 'ready' && <>
        <div className="zoom">
          <button className="disc" title="Zoom in" disabled={zoom >= 2.2} onClick={() => adjust(.3)}><Icon name="plus"/></button>
          <button className="disc" title="Zoom out" disabled={zoom <= .7} onClick={() => adjust(-.3)}><Icon name="minus"/></button>
          <button className="disc" title="Reset view" onClick={() => reset(false)}><Icon name="reset"/></button>
        </div>
        <div className="model-controls">
          <div className="finishes" aria-label="Metal finish" role="group">
            {finishes.map((item, i) => <button key={item.name} title={item.name}
              aria-pressed={i === finish} onClick={() => {
                setFinish(i)
                target.current.color = item.color
                redraw.current()
              }}><i style={{backgroundColor: item.color}}/></button>)}
            <span>{finishes[finish].name}</span>
          </div>
          <div className={'hint' + (moved ? ' moved' : '')}><Icon name="rotate"/>Drag to rotate</div>
          <div className="parts" aria-label="Assembly" role="group">
            <button aria-pressed={!split} onClick={() => reset(false)}>Assembled</button>
            <button aria-pressed={split} onClick={() => reset(true)}>Exploded</button>
          </div>
        </div>
      </>}
    </section>
  )
}
