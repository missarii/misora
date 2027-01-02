import { reactive, ref } from 'vue'

const todayKey = () => {
  const d = new Date()
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
}

export const state = reactive({
  tasks: [],
  selectedDate: todayKey(),
  filter: '',
  loading: false,
})

export function tasksOf(date) {
  return state.tasks.filter((t) => t.date === date)
}

export async function loadTasks() {
  state.loading = true
  try {
    const res = await fetch('/api/tasks')
    state.tasks = await res.json()
  } finally {
    state.loading = false
  }
}

export async function addTask({ text, priority, date, description }) {
  const res = await fetch('/api/tasks', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, priority, date, description }),
  })
  const task = await res.json()
  state.tasks.unshift(task)
  return task
}

export async function updateTask(id, patch) {
  const res = await fetch('/api/tasks/' + id, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(patch),
  })
  const updated = await res.json()
  const idx = state.tasks.findIndex((t) => t.id === id)
  if (idx !== -1) state.tasks[idx] = updated
  return updated
}

export async function deleteTask(id) {
  await fetch('/api/tasks/' + id, { method: 'DELETE' })
  state.tasks = state.tasks.filter((t) => t.id !== id)
}

export async function addVoice(id, blob) {
  const fd = new FormData()
  fd.append('audio', blob, 'voice.webm')
  const res = await fetch('/api/tasks/' + id + '/voices', { method: 'POST', body: fd })
  const v = await res.json()
  const idx = state.tasks.findIndex((t) => t.id === id)
  if (idx !== -1) {
    if (!state.tasks[idx].voices) state.tasks[idx].voices = []
    state.tasks[idx].voices.push({ id: v.id, url: v.url })
  }
  return v
}

export async function removeVoice(voiceId, taskId) {
  await fetch('/api/voices/' + voiceId, { method: 'DELETE' })
  const idx = state.tasks.findIndex((t) => t.id === taskId)
  if (idx !== -1 && state.tasks[idx].voices) {
    state.tasks[idx].voices = state.tasks[idx].voices.filter((v) => v.id !== voiceId)
  }
}

export async function updateVoiceDescription(voiceId, description) {
  const res = await fetch('/api/voices/' + voiceId, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ description })
  })
  const updated = await res.json()
  // Update local state
  for (const task of state.tasks) {
    if (task.voices) {
      const vIdx = task.voices.findIndex(v => v.id === voiceId)
      if (vIdx !== -1) {
        task.voices[vIdx] = { ...task.voices[vIdx], ...updated }
        break
      }
    }
  }
  return updated
}

export async function daysSummary(n = 7) {
  const res = await fetch('/api/days?n=' + n)
  return res.json()
}

export { todayKey }
