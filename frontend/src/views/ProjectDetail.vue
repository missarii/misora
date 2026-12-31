<template>
  <div>
    <div class="section-head"><h3>{{ project ? project.title : 'Project' }}</h3><span class="badge">{{ entries.length }} items</span><div class="line"></div></div>
    <div style="margin-bottom:16px;display:flex;gap:10px">
      <button class="btn-add" @click="openText">Add Text</button>
      <button class="btn-add" @click="toggleRecord" :style="recording ? 'background:linear-gradient(90deg,var(--red),var(--pink))' : ''">
        {{ recording ? 'Stop recording' : 'Record voice' }}
      </button>
    </div>
    <div v-if="!entries.length" class="empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg><br>
      No items yet. Add text or record a voice note.
    </div>
    <div class="board">
      <div v-for="e in entries" :key="e.id" class="task">
        <div class="task-body">
          <div v-if="e.kind === 'text'" class="task-text" style="white-space:pre-wrap">{{ e.content }}</div>
          <div v-else>
            <div class="task-text">Voice note</div>
            <div style="margin-top:8px">
              <audio :src="e.url" controls style="width:100%;height:32px"></audio>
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
let mediaRecorder = null
let audioChunks = []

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

async function removeEntry(e) {
  await fetch('/api/project-entries/' + e.id, { method: 'DELETE' })
  entries.value = entries.value.filter((x) => x.id !== e.id)
}

onMounted(load)
</script>
