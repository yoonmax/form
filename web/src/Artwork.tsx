export function Mark() {
  return (
    <svg viewBox="0 0 184 35" fill="currentColor" role="img" aria-label="FORM">
      <path d="M0 1h33v5.7H6.5V15H29v5.7H6.5V34H0z"/>
      <path fillRule="evenodd" d="M60.5.3c12 0 20 6.7 20 17.2s-8 17.2-20 17.2-20-6.7-20-17.2S48.5.3 60.5.3zm0 5.7c-8.3 0-13.3 4.5-13.3 11.5S52.2 29 60.5 29s13.3-4.5 13.3-11.5S68.8 6 60.5 6z"/>
      <path fillRule="evenodd" d="M91 1h23q13 0 13 10.7 0 8.3-9.2 10.2L128.5 34h-8.7l-10.3-11.6h-12V34H91zm6.5 5.6v10.2H114q6.3 0 6.3-5.1T114 6.6z"/>
      <path d="M139 34V1h8l14.4 21.3L175.8 1h8v33h-6.5V9.8L161.4 33 145.5 9.8V34z"/>
    </svg>
  )
}

const paths = {
  play: <path fill="currentColor" stroke="none" d="M6.5 4.9C6.5 3.8 7.4 3.3 8.3 3.9L20 11c.8.5.8 1.5 0 2L8.3 20.1c-.9.6-1.8.1-1.8-1z"/>,
  pause: <path fill="currentColor" stroke="none" d="M5 4h5v16H5zm9 0h5v16h-5z"/>,
  volume: <><path d="M3 9h4l5-4v14l-5-4H3z"/><path d="M15.5 8.6a5.1 5.1 0 0 1 0 6.8M18.5 5.7a9.3 9.3 0 0 1 0 12.6"/></>,
  muted: <path d="M3 9h4l5-4v14l-5-4H3zM16 10l5 5m0-5-5 5"/>,
  expand: <path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5"/>,
  shrink: <path d="M9 4v5H4m11-5v5h5M9 20v-5H4m11 5v-5h5"/>,
  close: <path d="M5 5l14 14m0-14L5 19"/>,
  reset: <path d="M4 10a8 8 0 1 1 .6 6M4 4v6h6"/>,
  plus: <path d="M5 12h14M12 5v14"/>,
  minus: <path d="M5 12h14"/>,
  rotate: <path d="M8 17.5C4.5 16.9 2 15.3 2 13c0-3.1 4-5.2 10-5.2s10 2.1 10 5.2c0 2.4-2.8 4.3-7.5 4.8M17 15l-3 3 3 3"/>,
  previous: <path d="M20 12H4m7-7-7 7 7 7"/>,
  next: <path d="M4 12h16m-7-7 7 7-7 7"/>,
  up: <path d="M12 20V4m-7 7 7-7 7 7"/>,
  external: <path d="M5 19 19 5M6 5h13v13"/>,
}

export function Icon({name, size = 22}: {name: keyof typeof paths, size?: number}) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>
}
