import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('./views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('./views/Dashboard.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/residents',
    name: 'Residents',
    component: () => import('./views/Residents.vue')
  },
  {
    path: '/health-checks',
    name: 'HealthChecks',
    component: () => import('./views/HealthChecks.vue')
  },
  {
    path: '/appointments',
    name: 'Appointments',
    component: () => import('./views/Appointments.vue')
  },
  {
    path: '/statistics',
    name: 'Statistics',
    component: () => import('./views/Statistics.vue')
  },
  {
    path: '/alerts',
    name: 'Alerts',
    component: () => import('./views/Alerts.vue')
  },
  {
    path: '/health-knowledge',
    name: 'HealthKnowledge',
    component: () => import('./views/HealthKnowledge.vue')
  },
  {
    path: '/consultations',
    name: 'Consultations',
    component: () => import('./views/Consultations.vue')
  },
  {
    path: '/medicines',
    name: 'Medicines',
    component: () => import('./views/Medicines.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const user = localStorage.getItem('user')
  if (to.meta.requiresAuth !== false && !user) {
    next('/login')
  } else if (to.path === '/login' && user) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
