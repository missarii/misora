<template>
  <div>
    <div class="hero" style="height:140px">
      <div class="hero-text">
        <h2 style="font-size:24px">Today's Board</h2>
        <p>{{ todayLabel }}</p>
      </div>
      <div class="stats">
        <div class="stat"><b style="color:var(--cyan)">{{ total }}</b><small>Tasks</small></div>
        <div class="stat"><b style="color:var(--green)">{{ done }}</b><small>Done</small></div>
        <div class="stat"><b style="color:var(--pink)">{{ active }}</b><small>Active</small></div>
      </div>
    </div>
    <div class="section-head" style="margin-top:26px"><h3>Today's Tasks</h3><span class="badge">{{ total }} tasks</span><div class="line"></div></div>
    <TaskBoard />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { state, tasksOf } from '../store/tasks'
import TaskBoard from '../components/TaskBoard.vue'

const todayKey = (() => { const d = new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0') })()

onMounted(() => { state.selectedDate = todayKey })

const todayLabel = computed(() => new Date().toLocaleDateString('en', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }))
const list = computed(() => tasksOf(todayKey))
const total = computed(() => list.value.length)
const done = computed(() => list.value.filter((t) => t.done).length)
const active = computed(() => list.value.filter((t) => !t.done).length)
</script>
