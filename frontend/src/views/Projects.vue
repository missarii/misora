<template>
  <div>
    <div class="section-head"><h3>Projects</h3><span class="badge">{{ projects.length }} projects</span><div class="line"></div></div>
    <div style="margin-bottom:16px">
      <button class="btn-add" @click="openCreate">New Project</button>
    </div>
    <div v-if="!projects.length" class="empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg><br>
      No projects yet. Create one to store texts and voice notes.
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px">
      <div v-for="p in projects" :key="p.id" class="task" style="cursor:pointer;aspect-ratio:1/1;display:flex;flex-direction:column;justify-content:space-between;min-height:150px" @click="openProject(p)">
        <div class="task-body" style="flex:1;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="width:44px;height:44px;margin-bottom:10px;opacity:.7"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>
          <div class="task-text" style="font-weight:700">{{ p.title }}</div>
          <div class="task-meta"><span class="time">{{ new Date(p.created_at).toLocaleDateString() }}</span></div>
        </div>
        <div class="task-acts" style="justify-content:center">
          <button class="icon-btn del" title="Delete project" @click.stop="removeProject(p)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </div>
    </div>

    <!-- create modal -->
    <div class="modal-bg" :class="{ open: createOpen }" @click.self="createOpen = false">
      <div class="modal">
        <h3>New Project</h3>
        <p>Give your project a title.</p>
        <textarea v-model="newTitle" placeholder="Project title..." style="height:60px"></textarea>
        <div class="modal-acts">
          <button class="btn-ghost" @click="createOpen = false">Cancel</button>
          <button class="btn-add" @click="createProject">Create</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const projects = ref([])
const createOpen = ref(false)
const newTitle = ref('')

async function load() {
  const res = await fetch('/api/projects')
  projects.value = await res.json()
}

function openCreate() { newTitle.value = ''; createOpen.value = true }

async function createProject() {
  const t = newTitle.value.trim()
  if (!t) return
  const res = await fetch('/api/projects', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: t }) })
  const p = await res.json()
  projects.value.unshift(p)
  createOpen.value = false
}

function openProject(p) { router.push('/projects/' + p.id) }

async function removeProject(p) {
  await fetch('/api/projects/' + p.id, { method: 'DELETE' })
  projects.value = projects.value.filter((x) => x.id !== p.id)
}

onMounted(load)
</script>
