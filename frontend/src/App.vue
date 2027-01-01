<template>
  <canvas id="particles"></canvas>
  <div class="blob b1"></div>
  <div class="blob b2"></div>
  <div class="blob b3"></div>

  <div class="app">
    <aside class="sidebar" :class="{ collapsed }" id="sidebar">
      <div class="logo">
        <div class="logo-mark" style="background:transparent;box-shadow:none;animation:none;padding:0;overflow:hidden">
          <img src="/logo.png" alt="logo" style="width:100%;height:100%;object-fit:contain" />
        </div>
        <div><h1>MISORA</h1><span>Intelligent Work Scheduler</span></div>
      </div>
      <nav class="nav">
        <router-link class="nav-item" to="/" active-class="active" exact-active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg><span>Dashboard</span>
        </router-link>
        <router-link class="nav-item" to="/today" active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg><span>Today Board</span>
        </router-link>
        <router-link class="nav-item" to="/week" active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg><span>Last 7 Days</span>
        </router-link>
        <router-link class="nav-item" to="/all" active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r="1.4" fill="currentColor" stroke="none"/><circle cx="3.5" cy="12" r="1.4" fill="currentColor" stroke="none"/><circle cx="3.5" cy="18" r="1.4" fill="currentColor" stroke="none"/></svg><span>All Tasks</span>
        </router-link>
        <router-link class="nav-item" to="/projects" active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg><span>Projects</span>
        </router-link>
        <router-link class="nav-item" to="/map-planner" active-class="active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg><span>Map Planner</span>
        </router-link>
      </nav>
      <button class="collapse-btn" title="Toggle sidebar" @click="collapsed = !collapsed">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="14 6 8 12 14 18"/></svg>
      </button>
      <div class="side-footer" style="margin-top:auto">
        <div class="avatar">M</div>
        <div><b style="font-size:13px">Missari</b><small>Workspace Owner</small></div>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="page-title"><span>{{ crumb }}</span><small>{{ crumbSub }}</small></div>
        <div class="search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.5" y2="16.5"/></svg>
          <input v-model="filter" placeholder="Search tasks..."/>
        </div>
        <div class="clock"><b>{{ clock }}</b><small>{{ dateLine }}</small></div>
        <button class="btn-add" @click="openModal">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg> Add Task
        </button>
      </header>
      <div class="content" id="content">
        <router-view />
      </div>
    </div>
  </div>

  <div class="modal-bg" :class="{ open: modalOpen }" @click.self="modalOpen = false">
    <div class="modal">
      <h3>Add New Task</h3>
      <p>{{ modalDateLine }}</p>
      <textarea v-model="taskText" placeholder="Write the task for this day..."></textarea>
      <textarea v-model="taskDesc" placeholder="Description (optional)..." style="height:60px;margin-top:8px"></textarea>
      <div style="margin:10px 0 4px;display:flex;align-items:center;gap:10px;flex-wrap:wrap">
        <button type="button" class="btn-ghost" @click="toggleRecord" :style="recording ? 'color:var(--red);border-color:var(--red)' : ''">
          {{ recording ? 'Stop recording' : 'Record voice note' }}
        </button>
        <span v-if="recording" style="color:var(--red);font-size:12px;font-weight:700">Recording...</span>
        <audio v-if="recordedUrl" :src="recordedUrl" controls style="height:32px"></audio>
        <button v-if="recordedUrl" type="button" class="btn-ghost" @click="clearRecording">Remove</button>
      </div>
      <div class="priorities">
        <div class="prio" :class="{ sel: prio === 'high' }" data-p="high" @click="prio='high'">HIGH</div>
        <div class="prio" :class="{ sel: prio === 'medium' }" data-p="medium" @click="prio='medium'">MEDIUM</div>
        <div class="prio" :class="{ sel: prio === 'low' }" data-p="low" @click="prio='low'">LOW</div>
      </div>
      <div class="modal-acts">
        <button class="btn-ghost" @click="modalOpen = false; clearRecording()">Cancel</button>
        <button class="btn-add" @click="saveTask">Save Task</button>
      </div>
    </div>
  </div>

  <div id="toast" :class="{ show: toastShow }">{{ toastMsg }}</div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { state, todayKey, addTask, addVoice, loadTasks } from './store/tasks'

const collapsed = ref(false)
const modalOpen = ref(false)
const prio = ref('medium')
const taskText = ref('')
const taskDesc = ref('')
const recording = ref(false)
const recordedBlob = ref(null)
const recordedUrl = ref('')
let mediaRecorder = null
let audioChunks = []
const toastMsg = ref('')
const toastShow = ref(false)
let toastTimer = null

const clock = ref('00:00:00')
const dateLine = ref('')
let clockTimer = null

const route = useRoute()

const crumbMap = {
  '/': { t: 'Dashboard', s: 'Your daily command center' },
  '/today': { t: 'Today Board', s: "Today's tasks" },
  '/week': { t: 'Last 7 Days', s: 'Weekly overview' },
  '/all': { t: 'All Tasks', s: 'Everything you have' },
  '/projects': { t: 'Projects', s: 'Your project spaces' },
  '/map-planner': { t: 'Map Planner', s: 'Interactive flowcharts' },
}
const crumb = computed(() => {
  if (route.path.startsWith('/projects/') && route.path !== '/projects') return 'Project'
  return (crumbMap[route.path] || crumbMap['/']).t
})
const crumbSub = computed(() => {
  if (route.path.startsWith('/projects/') && route.path !== '/projects') return 'Project space'
  return (crumbMap[route.path] || crumbMap['/']).s
})

const filter = ref('')
watch(filter, (v) => { state.filter = v })

const modalDateLine = computed(() => {
  const d = new Date(state.selectedDate + 'T12:00:00')
  return 'Adding to: ' + d.toLocaleDateString('en', { weekday: 'long', month: 'long', day: 'numeric' })
})

function openModal() {
  modalDateLine.value
  modalOpen.value = true
  setTimeout(() => {
    const ta = document.querySelector('.modal textarea')
    if (ta) ta.focus()
  }, 200)
}

function showToast(msg) {
  toastMsg.value = msg
  toastShow.value = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toastShow.value = false), 2200)
}

async function toggleRecord() {
  if (recording.value) {
    if (mediaRecorder) mediaRecorder.stop()
    recording.value = false
    return
  }
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    if (window.__showToast) window.__showToast('Voice recording not supported')
    return
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    audioChunks = []
    mediaRecorder = new MediaRecorder(stream)
    mediaRecorder.ondataavailable = (e) => { if (e.data.size > 0) audioChunks.push(e.data) }
    mediaRecorder.onstop = () => {
      const blob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' })
      recordedBlob.value = blob
      if (recordedUrl.value) URL.revokeObjectURL(recordedUrl.value)
      recordedUrl.value = URL.createObjectURL(blob)
      stream.getTracks().forEach((t) => t.stop())
    }
    mediaRecorder.start()
    recording.value = true
  } catch (e) {
    if (window.__showToast) window.__showToast('Microphone access denied')
  }
}

function clearRecording() {
  recordedBlob.value = null
  if (recordedUrl.value) URL.revokeObjectURL(recordedUrl.value)
  recordedUrl.value = ''
}

async function saveTask() {
  const v = taskText.value.trim()
  if (!v) {
    const inp = document.querySelector('.modal textarea')
    if (inp && window.gsap) window.gsap.fromTo(inp, { x: -8 }, { x: 0, duration: 0.4, ease: 'elastic.out(1,.3)' })
    return
  }
  const task = await addTask({ text: v, priority: prio.value, date: state.selectedDate, description: taskDesc.value.trim() || null })
  if (recordedBlob.value) {
    try { await addVoice(task.id, recordedBlob.value) } catch (e) {}
  }
  taskText.value = ''
  taskDesc.value = ''
  clearRecording()
  modalOpen.value = false
  showToast('Task added to board')
}

// expose toast to children via global? We'll provide via window event or prop. Simpler: dispatch.
window.__showToast = showToast

function updateClock() {
  const n = new Date()
  clock.value = n.toLocaleTimeString('en-US', { hour12: true, hour: '2-digit', minute: '2-digit', second: '2-digit' })
  dateLine.value = n.toLocaleDateString('en', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(() => {
  updateClock()
  clockTimer = setInterval(updateClock, 1000)
  loadTasks()
  // greet handled in Dashboard view maybe
  initParticles()
  // entrance animations
  if (window.gsap) {
    window.gsap.from('.sidebar', { x: -80, opacity: 0, duration: 0.7, ease: 'power3.out' })
    window.gsap.from('.topbar', { y: -50, opacity: 0, duration: 0.7, delay: 0.1, ease: 'power3.out' })
  }
})

onUnmounted(() => {
  if (clockTimer) clearInterval(clockTimer)
})

function initParticles() {
  const pc = document.getElementById('particles')
  if (!pc) return
  const px = pc.getContext('2d')
  let PW, PH
  const parts = []
  function pResize() { PW = pc.width = innerWidth; PH = pc.height = innerHeight }
  pResize()
  window.addEventListener('resize', pResize)
  for (let i = 0; i < 90; i++) parts.push({ x: Math.random() * innerWidth, y: Math.random() * innerHeight, r: Math.random() * 1.8 + 0.4, vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.3, o: Math.random() * 0.5 + 0.15, c: ['139,92,246', '34,211,238', '244,114,182'][i % 3] })
  ;(function pLoop() {
    px.clearRect(0, 0, PW, PH)
    parts.forEach((p) => {
      p.x += p.vx; p.y += p.vy
      if (p.x < 0) p.x = PW; if (p.x > PW) p.x = 0; if (p.y < 0) p.y = PH; if (p.y > PH) p.y = 0
      px.beginPath(); px.arc(p.x, p.y, p.r, 0, 7); px.fillStyle = `rgba(${p.c},${p.o})`; px.fill()
    })
    for (let i = 0; i < parts.length; i++) for (let j = i + 1; j < parts.length; j++) {
      const a = parts[i], b = parts[j], dx = a.x - b.x, dy = a.y - b.y, d = dx * dx + dy * dy
      if (d < 130 * 130) {
        px.beginPath(); px.moveTo(a.x, a.y); px.lineTo(b.x, b.y)
        px.strokeStyle = `rgba(139,92,246,${(1 - d / 16900) * 0.12})`; px.lineWidth = 0.6; px.stroke()
      }
    }
    requestAnimationFrame(pLoop)
  })()
}
</script>

<style scoped>
/* component-specific none; global in main.css */
</style>
