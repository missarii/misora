<template>
  <div>
    <div v-if="!fullscreen">
      <div class="section-head"><h3>Map Planner</h3><span class="badge">{{ projects.length }} projects</span><div class="line"></div></div>
      <div style="margin-bottom:16px">
        <button class="btn-add" @click="fullscreen = true">Open Map Planner (full screen)</button>
      </div>
      <div v-if="!projects.length" class="empty">
        No Map Planner projects yet. Open full screen to create one.
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px" v-else>
        <div v-for="p in projects" :key="p.id" class="task" style="cursor:pointer" @click="fullscreen = true">
          <div class="task-body">
            <div class="task-text" style="font-weight:700">{{ p.title }}</div>
            <div class="task-meta"><span class="time">{{ p.description }}</span></div>
            <div class="task-meta"><span class="time">{{ new Date(p.created_at).toLocaleDateString() }}</span></div>
          </div>
        </div>
      </div>
    </div>

    <div v-else style="position:fixed;inset:0;z-index:9999;background:#07070f;padding:8px;display:flex;flex-direction:column">
      <div style="display:flex;justify-content:flex-end;margin-bottom:6px">
        <button class="btn-add" @click="fullscreen = false">Exit full screen</button>
      </div>
      <iframe src="/map-planner/" style="flex:1;width:100%;border:1px solid var(--stroke);border-radius:12px;background:#0b0f19" title="Map Planner"></iframe>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
const fullscreen = ref(false)
const projects = ref([])
async function load() {
  const res = await fetch('/api/map/projects')
  projects.value = await res.json()
}
onMounted(load)
</script>
