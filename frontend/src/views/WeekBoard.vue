<template>
  <div>
    <div class="section-head"><h3>Last 7 Days</h3><span class="badge">{{ weekCount }} tasks this week</span><div class="line"></div></div>
    <DayBoxes />
    <div class="section-head" style="margin-top:26px"><h3>{{ boardTitle }}</h3><span class="badge">{{ boardBadge }}</span><div class="line"></div></div>
    <TaskBoard />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { state } from '../store/tasks'
import DayBoxes from '../components/DayBoxes.vue'
import TaskBoard from '../components/TaskBoard.vue'

const todayKey = (() => { const d = new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0') })()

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
</script>
