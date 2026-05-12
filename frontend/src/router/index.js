import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue'
import Detect from '@/views/Detect.vue'
import Diseases from '@/views/Diseases.vue'
import ModelInfo from '@/views/ModelInfo.vue'
import Statistics from '@/views/Statistics.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/detect',
    name: 'Detect',
    component: Detect
  },
  {
    path: '/diseases',
    name: 'Diseases',
    component: Diseases
  },
  {
    path: '/model-info',
    name: 'ModelInfo',
    component: ModelInfo
  },
  {
    path: '/statistics',
    name: 'Statistics',
    component: Statistics
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
