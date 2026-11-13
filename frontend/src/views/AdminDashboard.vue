<template>
    <PortalLayout
        title="Welcome to Admin Dashboard!"
        description="Manage students, examiners, courses, examinations and monitor portal activities."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SummaryCards v-bind:cards="adminStats" />

        <QuickActions v-bind:actions="quickActions" />

    </PortalLayout>
</template>
<script setup>
import {ref, computed, onMounted} from 'vue'
import api, { errorMessage } from '../api.js'
import PortalLayout from '@/layouts/PortalLayout.vue';
import SummaryCards from '@/components/common/SummaryCards.vue';
import MessageBox from '@/components/common/MessageBox.vue';
import QuickActions from '@/components/dashboard/QuickActions.vue';

const message = ref('')
const stats = ref({})

onMounted(async () => {
    try{
        const response = await api.get('/admin/dashboard')
        stats.value = response.data
    } catch(error) {
        message.value = errorMessage(error)
    }
})

const adminStats = computed(() => [
    { title: 'Total Students', value: stats.value.total_student ?? 0, description: 'Resgitered students'},
    { title: 'Total Examiners', value: stats.value.total_examiner ?? 0, description: 'Examiners in portal' },
    { title: 'Total Courses', value: stats.value.total_courses ?? 0, description: 'Available courses' },
    { title: 'Total Exams', value: stats.value.total_exams ?? 0, description: 'Created examinations' },
    { title: 'Total Slots', value: stats.value.total_slots ?? 0, description: 'Exam slots created' },
    { title: 'Total Bookings', value: stats.value.total_booking ?? 0, description: 'Slots booked by students' }
])

const quickActions = [
    { name: 'Manage Student', description: 'View and activate / deactivate students', path: '/admin/students' },
    { name: 'Add Examiner', description: 'Create an examiner account', path: '/admin/examiners' },
    { name: 'Manage Courses', description: 'Create and update courses', path: '/admin/courses' },
    { name: 'Create Exam', description: 'Schedule a new examination', path: '/admin/exams' }

]
</script>
