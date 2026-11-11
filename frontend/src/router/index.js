import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginPage.vue')
    },
    {
      path:'/register',
      name:'register',
      component: () => import('../views/RegistrationPage.vue')
    },
    {
      path: '/admin/dashboard',
      name: 'admin_dashborad',
      component: () => import('../views/AdminDashboard.vue')
    },
    {
      path: '/student/dashboard',
      name: 'student_dashboard',
      component: ()  => import('../views/StudentDashboard.vue')
    },
    {
      path: '/examiner/dashboard',
      name: 'examiner_dashboard',
      component: () => import('../views/ExaminerDashboard.vue')
    },
  ],
})

export default router
