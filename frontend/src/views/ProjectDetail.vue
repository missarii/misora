<template>
  <div>
    <div class="section-head"><h3>{{ project ? project.title : 'Project' }}</h3><span class="badge">{{ entries.length }} items</span><div class="line"></div></div>
    <div style="margin-bottom:16px;display:flex;gap:10px">
      <button class="btn-add" @click="openText">Add Text</button>
      <button class="btn-add" @click="toggleRecord" :style="recording ? 'background:linear-gradient(90deg,var(--red),var(--pink))' : ''">
        {{ recording ? 'Stop recording' : 'Record voice' }}
        <span v-if="recording" class="recording-indicator">
          <span class="recording-bar"></span>
          <span class="recording-bar"></span>
          <span class="recording-bar"></span>
          <span class="recording-bar"></span>
        </span>
      </button>
    </div>
    <div v-if="!entries.length" class="empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg><br>
      No items yet. Add text or record a voice note.
    </div>
    <div class="board">
      <div v-for="e in entries" :key="e.id" :data-id="e.id" class="task">
        <div class="task-body">
          <div v-if="e.kind === 'text'" class="task-text" style="white-space:pre-wrap">{{ e.content }}</div>
          <div v-else>
            <div class="task-text">Voice note</div>
            <div style="margin-top:8px">
              <div class="voice-note" style="display:flex;align-items:center;gap:8px">
  <button class="icon-btn play" :title="playingId === e.id && !audioPaused ? 'Pause' : 'Play'" @click="playAudio(e)">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <polygon v-if="playingId !== e.id || audioPaused" points="5,3 19,12 5,21"/>
      <g v-else>
        <rect x="6" y="4" width="4" height="16"/>
        <rect x="14" y="4" width="4" height="16"/>
      </g>
    </svg>
  </button>
  <button class="icon-btn del" title="Delete" @click="removeEntry(e)">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
  </button>
  <span v-if="playingId === e.id && !audioPaused" style="font-size:12px;color:var(--cyan)">Playing…</span>
            <div v-if="playingId === e.id" class="progress-bar" style="flex:1;height:4px;background:rgba(255,255,255,.2);border-radius:2px;overflow:hidden;cursor:pointer;margin-left:8px" @click="seekAudio(e, $event)">
              <div class="progress-fill" style="height:100%;width:0%;background:var(--cyan);border-radius:2px;transition:width .1s linear"></div>
            </div>
</div>
            </div>
          </div>
          <div class="task-meta"><span class="time">{{ new Date(e.created_at).toLocaleString() }}</span></div>
        </div>
        <div class="task-acts">
          <button class="icon-btn del" title="Delete" @click="removeEntry(e)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
    </div>

    <!-- text modal -->
    <div class="modal-bg" :class="{ open: textOpen }" @click.self="textOpen = false">
      <div class="modal">
        <h3>Add Text</h3>
        <p>Write text for this project.</p>
        <textarea v-model="textContent" placeholder="Enter text..." style="height:120px"></textarea>
        <div class="modal-acts">
          <button class="btn-ghost" @click="textOpen = false">Cancel</button>
          <button class="btn-add" @click="addText">Save</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const projectId = route.params.id
const project = ref(null)
const entries = ref([])
const textOpen = ref(false)
const textContent = ref('')
const recording = ref(false)
const playingId = ref(null)
const audioPaused = ref(false)
let mediaRecorder = null
let audioChunks = []
let audioElement = null

async function load() {
  const pres = await fetch('/api/projects')
  const list = await pres.json()
  project.value = list.find((p) => p.id === projectId) || { id: projectId, title: 'Project' }
  await loadEntries()
}

async function loadEntries() {
  const res = await fetch('/api/projects/' + projectId + '/entries')
  entries.value = await res.json()
}

function openText() { textContent.value = ''; textOpen.value = true }

async function addText() {
  const c = textContent.value.trim()
  if (!c) return
  const res = await fetch('/api/projects/' + projectId + '/entries/text', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ content: c }) })
  const e = await res.json()
  entries.value.push(e)
  textOpen.value = false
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
    mediaRecorder.ondataavailable = (ev) => { if (ev.data.size > 0) audioChunks.push(ev.data) }
    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' })
      stream.getTracks().forEach((t) => t.stop())
      const fd = new FormData()
      fd.append('audio', blob, 'voice.webm')
      const res = await fetch('/api/projects/' + projectId + '/entries/voice', { method: 'POST', body: fd })
      const e = await res.json()
      entries.value.push(e)
      if (window.__showToast) window.__showToast('Voice note added')
    }
    mediaRecorder.start()
    recording.value = true
  } catch (e) {
    if (window.__showToast) window.__showToast('Microphone access denied')
  }
}

async function playAudio(entry) {
  if (playingId.value === entry.id) {
    if (audioPaused.value) {
      audioElement.play()
      audioPaused.value = false
    } else {
      audioElement.pause()
      audioPaused.value = true
    }
    return
  }

  // Stop any other playing audio
  if (playingId.value) {
    audioElement.pause()
  }

  // Create new audio element
  audioElement = new Audio(entry.url)
  audioElement.onended = () => {
    playingId.value = null
    audioPaused.value = false
  }
  audioElement.ontimeupdate = () => {
    if (audioElement.duration) {
      const percent = (audioElement.currentTime / audioElement.duration) * 100
      const progressBar = document.querySelector(`.task[data-id="${entry.id}"] .progress-fill`)
      if (progressBar) progressBar.style.width = percent + '%'
    }
  }
  
  playingId.value = entry.id
  audioPaused.value = false
  audioElement.play()
}

function seekAudio(entry, event) {
  if (!audioElement || !audioElement.duration) return
  const progressBar = event.currentTarget
  const rect = progressBar.getBoundingClientRect()
  const percent = (event.clientX - rect.left) / rect.width
  audioElement.currentTime = percent * audioElement.duration
}

async function removeEntry(e) {
  await fetch('/api/project-entries/' + e.id, { method: 'DELETE' })
  entries.value = entries.value.filter((x) => x.id !== e.id)
}

onMounted(load)
</script>
