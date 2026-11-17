<template>
    <div class="dashboard-layout" v-bind:data-role="role">
        <Sidebar v-bind:menu-items="menu" />

        <main class="dashboard-content">

            <Topbar
                v-bind:user-name="userName"
                v-bind:user-id="userId"
            />

            <WelcomeBanner
                v-bind:title="title"
                v-bind:description="description"
            />

            <div class="page-body">
                <slot></slot>
            </div>

        </main>

    </div>
</template>

<script setup>
import {ref, computed, onMounted} from 'vue'
import api from "@/api"
import Sidebar from '@/components/common/Sidebar.vue';
import Topbar from '@/components/common/Topbar.vue';
import WelcomeBanner from '@/components/dashboard/WelcomeBanner.vue';

defineProps ({
    title: {
        type: String,
        required: true
    },
    description: {
        type: String,
        default: ''
    }
})

const role = localStorage.getItem('role')

const menus ={
    admin: [
        { name: 'Dashboard', path: '/admin/dashboard' },
        { name: 'Students', path: '/admin/students' },
        { name: 'Examiners', path: '/admin/examiners'},
        { name: 'Courses', path: '/admin/courses'},
        { name: 'Exams', path: '/admin/exams'},
        { name: 'Exam Slots', path: '/admin/slots'},
        { name: 'Bookings', path: '/admin/bookings'},
        { name: 'Profile', path: '/admin/profile' },
        { name: 'Centers', path: '/admin/centers'},
    ],
    examiner: [
        { name: 'Dashboard', path: '/examiner/dashboard'},
        {name: 'My Exams', path: '/examiner/exams'},
        {name: 'Slots', path: '/examiner/slots'},
        {name: 'Bookings', path: '/examiner/bookings'},
        {name: 'Profile', path: '/examiner/profile'}
    ],
    student: [
        {name: 'Home', path: '/student/dashboard'},
        {name: 'Exams', path: '/student/exams'},
        {name: 'Slots', path: '/student/slots'},
        {name: 'History', path: '/student/history'},
        {name: 'Results', path: '/student/results'},
        {name: 'Profile', path: '/student/profile'}
    ]
}

const menu = computed(() => menus[role] || [])

const userName = ref ('')
const userId = ref('')

onMounted(async () => {
    try {
        const response = await api.get('/me')
        userName.value = response.data.name || response.data.username
        userId.value = response.data.email_id
    } catch {
        userName.value = role || 'User'
        userId.value = ''
    }
})
</script>