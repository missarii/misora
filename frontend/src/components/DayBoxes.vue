<template>
  <div class="days">
    <div
      v-for="d in days"
      :key="d.key"
      class="day-box"
      :class="{ today: d.key === todayKey, active: d.key === state.selectedDate }"
      @click="select(d.key)"
    >
      <span v-if="d.count > 0 && !allDone(d.key)" class="dot"></span>
      <div class="dow">{{ d.dow }}</div>
      <div class="num">{{ d.num }}</div>
      <div class="cnt">{{ d.count ? d.done + '/' + d.count + ' done' : 'No tasks' }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { state } from '../store/tasks'

const todayKey = (() => {
  const d = new Date()
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
})()

const days = computed(() => {
  const out = []
  for (let i = 6; i >= 0; i--) {
    const d = new Date()
    d.setDate(d.getDate() - i)
    const key = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0')
    const list = state.tasks.filter((t) => t.date === key)
    out.push({
      key,
      dow: d.toLocaleDateString('en', { weekday: 'short' }),
      num: d.getDate(),
      count: list.length,
      done: list.filter((t) => t.done).length,
    })
  }
  return out
})

function allDone(key) {
  const list = state.tasks.filter((t) => t.date === key)
  return list.length > 0 && list.every((x) => x.done)
}

function select(k) {
  state.selectedDate = k
}
</script>
