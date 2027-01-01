<template>
  <div>
    <!-- HERO -->
    <div class="hero">
      <canvas id="hero3d"></canvas>
      <div class="hero-text">
        <h2 v-html="greet"></h2>
        <p>Here's your mission control. Add today's work, edit anything freely, and track your last 7 days at a glance.</p>
      </div>
      <div class="stats">
        <div class="stat"><b style="color:var(--cyan)">{{ stToday }}</b><small>Today</small></div>
        <div class="stat"><b style="color:var(--green)">{{ stDone }}</b><small>Done</small></div>
        <div class="stat"><b style="color:var(--pink)">{{ stActive }}</b><small>Active</small></div>
      </div>
    </div>

    <!-- LAST 7 DAYS -->
    <div class="section-head"><h3>Last 7 Days</h3><span class="badge">{{ weekCount }} tasks this week</span><div class="line"></div></div>
    <DayBoxes />

    <!-- BOARD -->
    <div class="section-head" style="margin-top:26px"><h3>{{ boardTitle }}</h3><span class="badge">{{ boardBadge }}</span><div class="line"></div></div>
    <TaskBoard />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { state, tasksOf } from '../store/tasks'
import DayBoxes from '../components/DayBoxes.vue'
import TaskBoard from '../components/TaskBoard.vue'

const todayKey = (() => { const d = new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0') })()

const greet = computed(() => {
  const h = new Date().getHours()
  const g = h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening'
  return g + ', <em>Missari</em>'
})

const todayTasks = computed(() => tasksOf(todayKey))
const stToday = computed(() => todayTasks.value.length)
const stDone = computed(() => todayTasks.value.filter((t) => t.done).length)
const stActive = computed(() => todayTasks.value.filter((t) => !t.done).length)

const weekCount = computed(() => {
  let c = 0
  for (let i = 0; i < 7; i++) {
    const d = new Date(); d.setDate(d.getDate() - i)
    const k = d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')
    c += state.tasks.filter((t) => t.date === k).length
  }
  return c
})

const boardTitle = computed(() => {
  const isToday = state.selectedDate === todayKey
  if (isToday) return "Today's Board"
  const d = new Date(state.selectedDate + 'T12:00:00')
  return d.toLocaleDateString('en', { weekday: 'long', month: 'long', day: 'numeric' })
})
const boardBadge = computed(() => {
  const l = state.tasks.filter((t) => t.date === state.selectedDate)
  const f = (state.filter || '').toLowerCase().trim()
  const filtered = f ? l.filter((t) => t.text.toLowerCase().includes(f)) : l
  return filtered.length + (filtered.length === 1 ? ' task' : ' tasks')
})

onMounted(() => {
  initHero3D()
  if (window.gsap) window.gsap.from('.hero', { y: 40, opacity: 0, duration: 0.8, delay: 0.25, ease: 'power3.out' })
})

function initHero3D() {
  try {
    const cv = document.getElementById('hero3d')
    if (!cv || !window.THREE) return
    const THREE = window.THREE
    const renderer = new THREE.WebGLRenderer({ canvas: cv, alpha: true, antialias: true })
    const scene = new THREE.Scene()
    const cam = new THREE.PerspectiveCamera(50, 1, 0.1, 100)
    cam.position.set(0, 0, 8)
    function size() {
      const r = cv.parentElement.getBoundingClientRect()
      renderer.setSize(r.width, r.height, false)
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
      cam.aspect = r.width / r.height
      cam.updateProjectionMatrix()
    }
    size()
    window.addEventListener('resize', size)
    const knot = new THREE.Mesh(new THREE.TorusKnotGeometry(1.55, 0.42, 180, 24), new THREE.MeshBasicMaterial({ color: 0x8b5cf6, wireframe: true, transparent: true, opacity: 0.5 }))
    knot.position.x = 4.2
    scene.add(knot)
    const knot2 = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0x22d3ee, wireframe: true, transparent: true, opacity: 0.35 }))
    knot2.position.set(-4.6, 0, -2)
    scene.add(knot2)
    const knot3 = new THREE.Mesh(new THREE.OctahedronGeometry(0.85, 1), new THREE.MeshBasicMaterial({ color: 0xf472b6, wireframe: true, transparent: true, opacity: 0.45 }))
    knot3.position.set(0, 3.5, -1.5)
    scene.add(knot3)
    const knot4 = new THREE.Mesh(new THREE.DodecahedronGeometry(0.95, 0), new THREE.MeshBasicMaterial({ color: 0x34d399, wireframe: true, transparent: true, opacity: 0.4 }))
    knot4.position.set(-2.5, -2.8, 1.5)
    scene.add(knot4)
    const geo = new THREE.BufferGeometry()
    const N = 260
    const pos = new Float32Array(N * 3)
    for (let i = 0; i < N * 3; i++) pos[i] = (Math.random() - 0.5) * 16
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3))
    scene.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xf472b6, size: 0.05, transparent: true, opacity: 0.7 })))
    let mx = 0, my = 0
    window.addEventListener('mousemove', (e) => { mx = e.clientX / innerWidth - 0.5; my = e.clientY / innerHeight - 0.5 })
    ;(function loop(t) {
      knot.rotation.x = t * 0.00022; knot.rotation.y = t * 0.0003
      knot2.rotation.x = -t * 0.00025; knot2.rotation.y = t * 0.00018
      knot3.rotation.x = t * 0.0003; knot3.rotation.z = t * 0.0002
      knot4.rotation.y = -t * 0.00028; knot4.rotation.x = t * 0.00015
      scene.rotation.y += (mx * 0.4 - scene.rotation.y) * 0.04
      scene.rotation.x += (my * 0.3 - scene.rotation.x) * 0.04
      renderer.render(scene, cam)
      requestAnimationFrame(loop)
    })(0)
  } catch (e) { console.warn('3D disabled', e) }
}
</script>
