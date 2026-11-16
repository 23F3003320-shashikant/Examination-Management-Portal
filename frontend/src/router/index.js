import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', name: 'login', component: () => import('../views/LoginPage.vue') },
    { path: '/register', name: 'register', component: () => import('../views/RegistrationPage.vue') },

    // ---------- ADMIN ----------
    { path: '/admin/dashboard', component: () => import('../views/AdminDashboard.vue'), meta: { role: 'admin' } },
    { path: '/admin/students', component: () => import('../views/AdminStudents.vue'), meta: { role: 'admin' } },
    { path: '/admin/examiners', component: () => import('../views/AdminExaminers.vue'), meta: { role: 'admin' } },
    { path: '/admin/courses', component: () => import('../views/AdminCourses.vue'), meta: { role: 'admin' } },
    { path: '/admin/exams', component: () => import('../views/AdminExams.vue'), meta: { role: 'admin' } },
    { path: '/admin/exams/:id', component: () => import('../views/AdminExamDetail.vue'), meta: { role: 'admin' } },
    { path: '/admin/slots', component: () => import('../views/AdminSlots.vue'), meta: { role: 'admin' } },
    { path: '/admin/bookings', component: () => import('../views/AdminBookings.vue'), meta: {role: 'admin'} },
    { path: '/admin/examiners/:id', component: () => import('../views/AdminExaminerDetail.vue'), meta: { role: 'admin' } },
    { path: '/admin/students/:id', component: () => import('../views/AdminStudentDetail.vue'), meta: { role: 'admin' } },
    { path: '/admin/profile', component: () => import('../views/ProfilePage.vue'), meta: { role: 'admin' } },
    { path: '/admin/centers', component: () => import('../views/AdminCenters.vue'), meta: { role: 'admin' } },
    
    // ---------- EXAMINER ----------
    { path: '/examiner/dashboard', component: () => import('../views/ExaminerDashboard.vue'), meta: { role: 'examiner' } },
    { path: '/examiner/exams', component: () => import('../views/ExaminerExams.vue'), meta: { role: 'examiner' } },
    { path: '/examiner/slots', component: () => import('../views/ExaminerSlots.vue'), meta: { role: 'examiner' } },
    { path: '/examiner/bookings', component: () => import('../views/ExaminerBookings.vue'), meta: { role: 'examiner' } },
    { path: '/examiner/profile', component: () => import('../views/ProfilePage.vue'), meta: { role: 'examiner' } },


    // ---------- STUDENT ----------
    { path: '/student/dashboard', component: () => import('../views/StudentDashboard.vue'), meta: { role: 'student' } },
    { path: '/student/exams', component: () => import('../views/StudentExams.vue'), meta: { role: 'student' } },
    { path: '/student/slots', component: () => import('../views/StudentSlots.vue'), meta: { role: 'student' } },
    { path: '/student/history', component: () => import('../views/StudentHistory.vue'), meta: { role: 'student' } },
    { path: '/student/results', component: () => import('../views/StudentResults.vue'), meta: { role: 'student' } },
    { path: '/student/profile', component: () => import('../views/ProfilePage.vue'), meta: { role: 'student' } },
    { path: '/student/exams/:id', component: () => import('../views/StudentExamDetail.vue'), meta: { role: 'student' } },
  ],
})

const validRoles = ['admin', 'examiner', 'student']

router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  const role = (localStorage.getItem('role') || '').trim().toLowerCase()
  const loggedIn = token && validRoles.includes(role)

  if (to.meta.role) {
    if (!loggedIn) return '/login'

    if (to.meta.role !== role) {
      const target = `/${role}/dashboard`
      if (to.path !== target) return target
    }
  }

  if (loggedIn && ['/', '/login', '/register'].includes(to.path)) {
    return `/${role}/dashboard`
  }
})

export default router