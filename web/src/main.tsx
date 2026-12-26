import {useCallback, useEffect, useRef, useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Icon, Mark} from './Artwork'
import Film from './Film'
import Viewer from './Viewer'
import './style.css'

const sections = {film: 'Film', viewer: '3D Viewer', process: 'Process'}
const shots = [
  {
    image: 'macro', title: 'Material',
    alt: 'Close-up of the hinge, cushion and metal shell',
    text: 'In Blender, a narrow strip of light skims the ear cup. Its reflection stays sharp along the machined edge and softens over the cushion.',
  },
  {
    image: 'exploded', title: 'Assembly',
    alt: 'The headband and both ear cups separated into their parts',
    text: 'Each layer of the ear cup travels along the axis of its driver. A Python script sets the spacing and brings each part back on a separate beat.',
  },
  {
    image: 'sound', title: 'Resonance',
    alt: 'Silver and blue particles forming ripples in darkness',
    text: 'The driver dissolves into a field of particles. The bass in the score sets the height of the ripples as the camera moves across the surface.',
  },
]

function Process() {
  const [index, setIndex] = useState(0)
  const shot = shots[index]
  const dialog = useRef<HTMLDialogElement>(null)
  const go = (by: number) => setIndex(i => (i + by + shots.length) % shots.length)
  const switchers = <>
    <button className="disc" aria-label="Previous still" onClick={() => go(-1)}><Icon name="previous"/></button>
    <button className="disc" aria-label="Next still" onClick={() => go(1)}><Icon name="next"/></button>
  </>
  return (
    <section id="process" aria-label="Creative process">
      <div className="studies">
        <div className="notes">
          <h2>Behind<br/> the film.</h2>
          <div className="caption" key={shot.title} aria-live="polite">
            <h3>{shot.title}</h3>
            <p>{shot.text}</p>
          </div>
          <div className="browse">{switchers}
            <span>0{index + 1} <span>/</span> 0{shots.length}</span>
          </div>
        </div>
        <button className="plate" aria-label="Enlarge still" onClick={() => dialog.current?.showModal()}>
          {shots.map((item, i) => <img key={item.image} aria-hidden={i !== index}
            className={index === i ? 'selected' : ''} loading="lazy" src={'/' + item.image + '.webp'} alt={item.alt}/>)}
          <span className="disc"><Icon name="expand"/></span>
        </button>
      </div>
      <footer>
        <a href="#film" aria-label="FORM home"><Mark/></a>
        <a href="https://github.com/yoonmax/form" target="_blank" rel="noopener noreferrer">Project files <Icon name="external" size={16}/></a>
        <a href="#film">Back to top <Icon name="up" size={16}/></a>
      </footer>
      <dialog ref={dialog} onKeyDown={event => {
        if (event.key === 'ArrowLeft') go(-1)
        if (event.key === 'ArrowRight') go(1)
      }}>
        <img loading="lazy" src={'/' + shot.image + '.webp'} alt={shot.alt}/>
        <button className="disc exit" aria-label="Close still" onClick={() => dialog.current?.close()}><Icon name="close"/></button>
        <div className="browse">{switchers}<span>{shot.title}</span></div>
      </dialog>
    </section>
  )
}

function App() {
  const [muted, setMuted] = useState(false)
  const [active, setActive] = useState(false)
  const [here, setHere] = useState('film')
  const toggleSound = useCallback(() => setMuted(m => !m), [])
  useEffect(() => {
    const start = location.hash.slice(1)
    if (start in sections) document.getElementById(start)?.scrollIntoView({behavior: 'instant'})
    const targets = document.querySelectorAll('main section')
    const watch = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.intersectionRatio >= .4) setHere(entry.target.id)
      })
    }, {rootMargin: '0px', threshold: .4})
    targets.forEach(section => watch.observe(section))
    return () => watch.disconnect()
  }, [])
  return <>
    <header inert={active}>
      <a href="#film" aria-label="FORM home"><Mark/></a>
      <nav aria-label="Main">
        {Object.entries(sections).map(([id, title]) =>
          <a key={id} href={'#' + id} aria-current={here === id ? 'location' : undefined}>{title}</a>)}
      </nav>
      <button className="sound" onClick={toggleSound} aria-label={muted ? 'Unmute film' : 'Mute film'}>
        <Icon name={muted ? 'muted' : 'volume'} size={20}/><span>Sound {muted ? 'off' : 'on'}</span>
      </button>
    </header>
    <main>
      <Film active={active} onActive={setActive} muted={muted} toggleSound={toggleSound}/>
      <div inert={active}>
        <Viewer/>
        <Process/>
      </div>
    </main>
  </>
}

createRoot(document.getElementById('root')!).render(<App/>)
