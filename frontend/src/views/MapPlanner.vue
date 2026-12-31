<template>
  <div :style="fullscreen ? 'position:fixed;inset:0;z-index:9999;background:#07070f;padding:8px;display:flex;flex-direction:column' : 'height:calc(100vh - 80px);min-height:500px'">
    <div class="section-head" v-if="!fullscreen"><h3>Map Planner</h3><span class="badge">Interactive flowcharts</span><div class="line"></div></div>
    <div style="display:flex;justify-content:flex-end;margin-bottom:6px" v-if="fullscreen">
      <button class="btn-add" @click="fullscreen = false">Exit full screen</button>
    </div>
    <iframe src="/map-planner" style="flex:1;width:100%;border:1px solid var(--stroke);border-radius:12px;background:#0b0f19" title="Map Planner"></iframe>
    <div style="margin-top:8px;display:flex;justify-content:flex-end" v-if="!fullscreen">
      <button class="btn-add" @click="fullscreen = true">Full screen</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const fullscreen = ref(false)
</script>
