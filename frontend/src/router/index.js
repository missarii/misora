import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import TodayBoard from '../views/TodayBoard.vue'
import WeekBoard from '../views/WeekBoard.vue'
import AllTasks from '../views/AllTasks.vue'
import Projects from '../views/Projects.vue'
import ProjectDetail from '../views/ProjectDetail.vue'
import MapPlanner from '../views/MapPlanner.vue'

const routes = [
  { path: '/', name: 'dashboard', component: Dashboard },
  { path: '/today', name: 'today', component: TodayBoard },
  { path: '/week', name: 'week', component: WeekBoard },
  { path: '/all', name: 'all', component: AllTasks },
  { path: '/projects', name: 'projects', component: Projects },
  { path: '/projects/:id', name: 'project-detail', component: ProjectDetail },
  { path: '/map-planner', name: 'map-planner', component: MapPlanner },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
