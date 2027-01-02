<template>
  <div class="board">
    <div v-if="!list.length" class="empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg><br>
      {{ filter ? 'No matching tasks' : 'No tasks for this day yet. Click "Add Task" to log one!' }}
    </div>
    <div v-for="(t, idx) in list" :key="t.id" class="task" :class="{ done: t.done }" :ref="(el) => setRef(el, t.id)">
      <button class="check" title="Toggle done" @click="toggle(t)">
        <svg viewBox="0 0 24 24" fill="none" stroke="#07070f" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 12.5 9.5 18 20 6.5"/></svg>
      </button>
      <div class="task-body">
        <div class="task-text" :contenteditable="editing === t.id" ref="textRefs" :data-id="t.id">{{ t.text }}</div>
        <div v-if="t.description" style="font-size:12.5px;color:var(--dim);margin-top:6px;white-space:pre-wrap">{{ t.description }}</div>
        <div class="task-meta">
          <span class="tag" :class="t.priority">{{ t.priority }}</span>
          <span class="time">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>
            {{ t.time }}
          </span>
        </div>
        <div v-if="t.voices && t.voices.length" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">
          <span v-for="v in t.voices" :key="v.id || v.url" style="display:inline-flex;align-items:center;gap:4px;background:rgba(255,255,255,.05);border:1px solid var(--stroke);border-radius:8px;padding:2px 8px;font-size:11px">
            <button class="icon-btn play" title="Play" @click="playVoice(v, t)" style="padding:4px">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polygon points="5,3 19,12 5,21"/></svg>
            </button>
            <button class="icon-btn edit" title="Edit description" @click="startEditVoiceDesc(v, t)" style="padding:4px">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
            </button>
            <button class="icon-btn del" title="Delete" @click="removeVoiceNote(v, t)" style="padding:4px">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
            </button>
            <span v-if="editingVoiceDesc?.voiceId === v.id && editingVoiceDesc.taskId === t.id">
          <input
            v-model="editingVoiceDesc.description"
            style="background:var(--bg-tertiary, #f3f4f6);border:1px solid var(--stroke,#d1d5db);border-radius:6px;padding:4px 8px;font-size:11px;color:var(--text-primary,#1a1a1a);width:auto;min-width:80px;max-width:300px;"
            @keydown.enter="saveVoiceDesc"
            @keydown.esc="cancelEditVoiceDesc"
            @blur="cancelEditVoiceDesc"
            />
        </span>
        <span v-else="v.description" style="color:var(--dim);font-size:10px;margin-left:6px;white-space:pre-wrap">{{ v.description }}</span>
          </span>
        </div>
        <div v-if="activeVoiceTask === t.id && activeVoiceUrl" style="margin-top:8px">
          <audio :src="activeVoiceUrl" controls autoplay style="width:100%;height:32px"></audio>
        </div>
      </div>

      <ConfirmDialog
        v-model:modelValue="deleteConfirm"
        :title="dialogTitle"
        :message="dialogMessage"
        @confirm="pendingDelete.value?.type === 'voice' ? confirmVoiceDelete : confirmTaskDelete"
        @cancel="deleteConfirm = false"
      />
      <div class="task-acts">
        <button class="icon-btn" title="Add voice note" @click="startRecording(t)" :style="recordingFor === t.id ? 'color:var(--red);border-color:var(--red)' : ''">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
        </button>
        <button class="icon-btn edit" title="Edit" @click="handleEdit(t)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
        </button>
        <button class="icon-btn del" title="Delete" @click="handleDelete(t)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import { state, updateTask, deleteTask, addVoice, removeVoice, updateVoiceDescription } from '../store/tasks'

const editing = ref(null)
const recordingFor = ref(null)
const activeVoiceTask = ref(null)
const activeVoiceUrl = ref(null)
// Voice description editing
const editingVoiceDesc = ref(null) // { voiceId, taskId, description }
let mediaRecorder = null
let audioChunks = []

// Confirmation dialog state
const deleteConfirm = ref(false)
const pendingDelete = ref(null) // { type: 'task' | 'voice', item: any, taskId: string }

const dialogTitle = computed(() => {
  return pendingDelete.value?.type === 'voice' ? 'Delete Voice Note' : 'Delete Task'
})

const dialogMessage = computed(() => {
  return pendingDelete.value?.type === 'voice'
    ? 'Are you sure you want to delete this voice note?'
    : 'Are you sure you want to delete this task?'
})

const props = defineProps({ filter: { type: String, default: '' } })

const list = computed(() => {
  let l = state.tasks.filter((t) => t.date === state.selectedDate)
  const f = (props.filter || state.filter || '').toLowerCase().trim()
  if (f) l = l.filter((t) => t.text.toLowerCase().includes(f))
  return l
})

function setRef() {}

async function toggle(t) {
  const newDone = !t.done
  await updateTask(t.id, { done: newDone })
  showToast(newDone ? 'Task completed!' : 'Task reopened')
}

function getTextEl(t) {
  // find element with data-id
  return document.querySelector(`.task-text[data-id="${t.id}"]`)
}

async function handleEdit(t) {
  if (editing.value === t.id) {
    // save
    const el = getTextEl(t)
    const v = (el?.innerText || '').trim()
    if (v) {
      await updateTask(t.id, { text: v })
      showToast('Task updated')
    }
    editing.value = null
  } else {
    editing.value = t.id
    await nextTick()
    const el = getTextEl(t)
    if (el) {
      el.focus()
      try { document.execCommand('selectAll', false, null) } catch (e) {}
      const sel = window.getSelection()
      if (sel) sel.collapseToEnd()
    }
    showToast('Editing — click ✎ again to save')
  }
}

function handleDelete(t) {
  pendingDelete.value = { type: 'task', item: t }
  deleteConfirm.value = true
}

async function confirmTaskDelete() {
  const { item: t } = pendingDelete.value || {}
  if (!t) return
  
  const el = document.querySelector(`.task[data-key="${t.id}"]`) || null
  const rows = document.querySelectorAll('.task')
  let target = null
  rows.forEach((r) => {
    if (r.querySelector(`.task-text[data-id="${t.id}"]`)) target = r
  })
  if (target && window.gsap) {
    window.gsap.to(target, { x: 60, opacity: 0, height: 0, marginBottom: 0, padding: 0, duration: 0.35, onComplete: async () => {
      await deleteTask(t.id)
      showToast('Task deleted')
    } })
  } else {
    await deleteTask(t.id)
    showToast('Task deleted')
  }
}

async function startRecording(t) {
  if (recordingFor.value === t.id) {
    // stop
    if (mediaRecorder) mediaRecorder.stop()
    recordingFor.value = null
    return
  }
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showToast('Voice recording not supported')
    return
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    audioChunks = []
    mediaRecorder = new MediaRecorder(stream)
    mediaRecorder.ondataavailable = (e) => { if (e.data.size > 0) audioChunks.push(e.data) }
    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' })
      stream.getTracks().forEach((tr) => tr.stop())
      try {
        await addVoice(t.id, blob)
        showToast('Voice note added')
      } catch (e) {
        showToast('Upload failed')
      }
    }
    mediaRecorder.start()
    recordingFor.value = t.id
  } catch (e) {
    showToast('Microphone access denied')
  }
}

function playVoice(v, t) {
  const url = typeof v === 'string' ? v : v.url
  if (activeVoiceUrl.value === url) {
    activeVoiceUrl.value = null
    activeVoiceTask.value = null
    return
  }
  activeVoiceUrl.value = url
  activeVoiceTask.value = t ? t.id : null
}

async function removeVoiceNote(v, t) {
  pendingDelete.value = { type: 'voice', item: v, taskId: t.id }
  deleteConfirm.value = true
}

async function confirmVoiceDelete() {
  const { item: v, taskId } = pendingDelete.value || {}
  if (!v || !taskId) return
  
  if (v.id) {
    await removeVoice(v.id, taskId)
  }
  showToast('Voice note deleted')
}

function startEditVoiceDesc(v, t) {
  editingVoiceDesc.value = {
    voiceId: v.id,
    taskId: t.id,
    description: v.description || ''
  }
  showToast('Editing description — press Enter to save, Escape to cancel')
}

async function saveVoiceDesc() {
  const edit = editingVoiceDesc.value
  if (!edit) return
  
  try {
    // Use the store action to update voice description
    await updateVoiceDescription(edit.voiceId, edit.description)
    showToast('Description updated')
  } catch (e) {
    showToast('Failed to update description')
  }
  editingVoiceDesc.value = null
}

function cancelEditVoiceDesc() {
  editingVoiceDesc.value = null
  showToast('Edit cancelled')
}


function showToast(msg) {
  if (window.__showToast) window.__showToast(msg)
}
</script>
