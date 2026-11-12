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
      name: 'admin-dashboard',
      component: () => import('../views/AdminDashboard.vue')
    },
    {
      path: '/student/dashboard',
      name: 'student-dashboard',
      component: ()  => import('../views/StudentDashboard.vue')
    },
    {
      path: '/examiner/dashboard',
      name: 'examiner-dashboard',
      component: () => import('../views/ExaminerDashboard.vue')
    },
    {
      path: '/admin/students',
      name: 'admin-student',
      component: () => import('../views/AdminStudents.vue')
    }
  ],
})

export default router
