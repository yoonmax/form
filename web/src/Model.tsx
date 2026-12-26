import {Suspense, useEffect, useLayoutEffect, useMemo, useRef} from 'react'
import {Canvas, useFrame, useLoader, useThree} from '@react-three/fiber'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {
  Box3, Color, Group, Mesh, MeshBasicMaterial, MeshStandardMaterial, MeshPhysicalMaterial, PlaneGeometry, PMREMGenerator, Scene,
  Vector3, MathUtils,
} from 'three'
import type {Target} from './Viewer'

// A small reflection studio, built locally to avoid any dependency on HDR files.
// Light values are in linear space and intentionally go beyond display white.
function Studio() {
  const {gl, scene, invalidate} = useThree()
  useLayoutEffect(() => {
    const room = new Scene()
    room.background = new Color(.15, .16, .18)
    function panel(x: number, y: number, z: number, w: number, h: number, color: Color) {
      const wall = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({color}))
      wall.position.set(x, y, z)
      wall.lookAt(0, 0, 0)
      room.add(wall)
    }
    panel(-4, 3, 3, 4, 6, new Color(5.2, 5.2, 5.2))
    panel(3, 0, 4, 1, 8, new Color(2.4, 2.45, 2.6))
    panel(5, 2.6, -2, 3, 8, new Color(3.1, 3.2, 3.35))
    panel(0, 5, 0, 6, 5, new Color(2.5, 2.42, 2.34))
    panel(-3, 0, -4, 2.5, 7, new Color(3.6, 4, 5.2))
    panel(0, -4, 0, 9, 6, new Color(.54, .52, .48))
    const generator = new PMREMGenerator(gl)
    const environment = generator.fromScene(room, .025, .1, 12, {size: 128})
    scene.environment = environment.texture
    generator.dispose()
    room.children.forEach(wall => {
      if (wall instanceof Mesh) {
        wall.geometry.dispose()
        wall.material.dispose()
      }
    })
    invalidate()
    return () => {
      scene.environment = null
      environment.dispose()
    }
  }, [scene, gl, invalidate])
  return <>
    <directionalLight position={[-3, 4, 2]} intensity={1.35} />
    <directionalLight position={[3, 3, -2]} intensity={1.5} color="#c6d9fc" />
  </>
}

// Artist-authored assembly axes from the Blender scene. The cups have a subtle
// inward cant. Spacing in local units follows that same axis on either side.
const offsets: Record<string, number> = {
  Shell: 1.05, Electronics: .72, Body: .38, Driver: .06, Cushion: -.24,
}
const lift: Record<string, number> = {Crown: .63, Arch: .45, Sling: .27, Hinge: .13}

function product(source: Group) {
  const model = source.clone()
  const pieces = model.children.map(node => {
    const [side, kind] = node.name.split('_')
    const group = side === 'R' || side === 'L' ? kind : side
    const distance = offsets[group] ?? 0
    const {min, max} = new Box3().setFromObject(node)
    const corners = Array.from({length: 8}, (_, i) => new Vector3(
      i & 1 ? min.x : max.x, i & 2 ? min.y : max.y, i & 4 ? min.z : max.z,
    ).sub(node.position))
    return {
      node, corners,
      start: node.position.clone(),
      offset: new Vector3((side === 'R' ? 1 : -1) * distance, (lift[group] ?? 0) - distance * .17, 0),
    }
  })
  // The cinematic fabric shader is procedural. At real-time scale, attenuate the
  // broad grazing highlight to retain black levels inside the cushions.
  const textiles = new Map<string, MeshPhysicalMaterial>()
  let finish: MeshStandardMaterial | undefined
  model.traverse(node => {
    if (!(node instanceof Mesh)) return
    const name = node.material.name
    if (name === 'Nappa' || name === 'Spacer knit') {
      if (!textiles.has(name)) {
        const mat = node.material.clone() as MeshPhysicalMaterial
        mat.sheen = 0
        mat.sheenColor.set(0)
        mat.specularIntensity = name === 'Nappa' ? .53 : .18
        mat.color.multiplyScalar(.72)
        mat.roughness = name === 'Nappa' ? .68 : .95
        textiles.set(name, mat)
      }
      node.material = textiles.get(name)
    }
    if (name === 'Satin titanium') {
      finish ??= node.material.clone()
      node.material = finish
    }
  })
  return {model, pieces, finish, textiles}
}

type Props = {
  target: Target
  ready: () => void
  error: () => void
  redraw: {current: () => void}
}

function Product({target, ready, error, redraw}: Props) {
  const {scene} = useLoader(GLTFLoader, '/form.glb')
  const {gl, invalidate} = useThree()
  const {model, pieces, finish, textiles} = useMemo(() => product(scene), [scene])
  const color = useMemo(() => new Color(), [])
  const point = useMemo(() => new Vector3(), [])
  const pose = useRef({...target})
  const reduced = useMemo(() => matchMedia('(prefers-reduced-motion: reduce)'), [])

  useEffect(() => {
    redraw.current = invalidate
    const el = gl.domElement
    el.addEventListener('webglcontextlost', error)
    ready()
    return () => {
      redraw.current = () => {}
      el.removeEventListener('webglcontextlost', error)
      finish?.dispose()
      textiles.forEach(mat => mat.dispose())
    }
  }, [ready, error, gl, invalidate, redraw, finish, textiles])

  useFrame(({camera, size}, dt) => {
    const p = pose.current
    const step = reduced.matches ? 1 : 1 - Math.exp(-12 * Math.min(dt, .05))
    let moving = false
    for (const axis of ['pitch', 'yaw', 'zoom', 'split'] as const) {
      const difference = target[axis] - p[axis]
      if (Math.abs(difference) < .0001) p[axis] = target[axis]
      else {
        p[axis] += difference * step
        moving = true
      }
    }
    if (finish) {
      color.set(target.color)
      const current = finish.color
      if (Math.abs(current.r - color.r) + Math.abs(current.g - color.g) + Math.abs(current.b - color.b) > .001) {
        finish.color.lerp(color, step)
        moving = true
      } else current.copy(color)
    }
    model.rotation.set(p.pitch, p.yaw, 0)
    // Adjust framing continuously as the assemblies move apart.
    const split = MathUtils.smoothstep(p.split, 0, 1)
    for (const part of pieces) part.node.position.copy(part.start).addScaledVector(part.offset, split)
    const aspect = size.width / size.height
    let distance = Math.max(6.6 + 2.1 * split, (5.75 + 5.85 * split) / aspect)
    // Keep even the outermost exploded shells inside the frustum on rotation.
    // The user's explicit zoom is applied after framing so it can fill the lens.
    const centerY = -.05 - split * .16
    const focal = 1.03 / Math.tan(MathUtils.degToRad(23 / 2))
    for (const part of pieces) {
      for (const corner of part.corners) {
        point.copy(corner).add(part.node.position).applyQuaternion(model.quaternion)
        const extent = Math.max(Math.abs(point.x) / aspect, Math.abs(point.y + centerY))
        distance = Math.max(distance, point.z + extent * focal)
      }
    }
    camera.position.z = distance / p.zoom
    model.position.y = centerY + MathUtils.smoothstep(p.zoom, 1, 2.2) * (.44 + split * .18)
    if (moving) invalidate()
  })
  return <primitive object={model} dispose={null}/>
}

export default function Model(props: Props) {
  return (
    <Canvas frameloop="demand" dpr={[1, 1.8]} camera={{position: [0, 0, 7], fov: 23, near: .1, far: 30}}
      gl={{antialias: true, alpha: true}} style={{pointerEvents: 'none'}}>
      <Suspense fallback={null}>
        <Studio/>
        <Product {...props}/>
      </Suspense>
    </Canvas>
  )
}
