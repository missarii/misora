<template>
  <div>
    <div class="section-head"><h3>All Tasks</h3><span class="badge">{{ filtered.length }} tasks</span><div class="line"></div></div>
    <div v-if="!filtered.length" class="empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg><br>
      {{ state.filter ? 'No matching tasks' : 'No tasks yet.' }}
    </div>
    <div class="board">
      <div v-for="t in filtered" :key="t.id" class="task" :class="{ done: t.done }">
        <button class="check" title="Toggle done" @click="toggle(t)">
          <svg viewBox="0 0 24 24" fill="none" stroke="#07070f" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 12.5 9.5 18 20 6.5"/></svg>
        </button>
        <div class="task-body">
          <div class="task-text">{{ t.text }}</div>
          <div v-if="t.description" style="font-size:12.5px;color:var(--dim);margin-top:4px;white-space:pre-wrap">{{ t.description }}</div>
          <div class="task-meta">
            <span class="tag" :class="t.priority">{{ t.priority }}</span>
            <span class="time">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>
              {{ t.date }} · {{ t.time }}
            </span>
          </div>
          <div v-if="activeVoiceTask === t.id && activeVoiceUrl" style="margin-top:8px">
            <audio :src="activeVoiceUrl" controls autoplay style="width:100%;height:32px"></audio>
          </div>
        </div>
        <div class="task-acts">
          <template v-for="v in (t.voices || [])" :key="v.id || v.url">
            <button class="icon-btn" title="Play voice note" @click="playVoice(v, t)">
              <svg viewBox="0 0 24 24" fill="currentColor" stroke="none"><polygon points="6,4 20,12 6,20"/></svg>
            </button>
            <button class="icon-btn del" title="Delete voice note" @click="removeVoiceNote(v, t)">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/></svg>
            </button>
          </template>
          <button class="icon-btn del" title="Delete" @click="handleDelete(t)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { state, updateTask, deleteTask, removeVoice } from '../store/tasks'

const filtered = computed(() => {
  let l = [...state.tasks].sort((a, b) => (a.date < b.date ? 1 : -1))
  const f = (state.filter || '').toLowerCase().trim()
  if (f) l = l.filter((t) => t.text.toLowerCase().includes(f))
  return l
})
const activeVoiceTask = ref(null)
const activeVoiceUrl = ref(null)

async function toggle(t) {
  const newDone = !t.done
  await updateTask(t.id, { done: newDone })
  showToast(newDone ? 'Task completed!' : 'Task reopened')
}
function handleDelete(t) {
  const rows = document.querySelectorAll('.task')
  let target = null
  rows.forEach((r) => { if (r.textContent.includes(t.text)) target = r })
  if (target && window.gsap) {
    window.gsap.to(target, { x: 60, opacity: 0, height: 0, marginBottom: 0, padding: 0, duration: 0.35, onComplete: async () => { await deleteTask(t.id); showToast('Task deleted') } })
  } else {
    deleteTask(t.id).then(() => showToast('Task deleted'))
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
  if (v.id) await removeVoice(v.id, t.id)
  showToast('Voice note deleted')
}
function showToast(msg) { if (window.__showToast) window.__showToast(msg) }
</script>
