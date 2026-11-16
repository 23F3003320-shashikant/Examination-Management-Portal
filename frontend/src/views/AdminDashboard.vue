<template>
    <PortalLayout
        title="Welcome to Admin Dashboard!"
        description="Manage students, examiners, courses, examinations and monitor portal activities."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SummaryCards v-bind:cards="adminStats" />

        <QuickActions v-bind:actions="quickActions" />

        <section class="charts-grid">
            <ChartCard title="Bookings by Status" type="doughnut" v-bind:labels="statusLabels" v-bind:values="statusValues" />
            <ChartCard title="Bookings per Exam" v-bind:labels="examLabels" v-bind:values="examBookings" />
            <ChartCard title="Average Score per Exam (%)" v-bind:labels="examLabels" v-bind:values="examAverages" v-bind:max="100" />
            <ChartCard title="Bookings in Last 6 Months" type="line" v-bind:labels="reports.monthly_bookings?.labels ?? []" v-bind:values="reports.monthly_bookings?.values ?? []" />
            <ChartCard title="Students per Course" v-bind:labels="reports.students_by_course?.labels ?? []" v-bind:values="reports.students_by_course?.values ?? []" />
        </section>

    </PortalLayout>
</template>
<script setup>
import {ref, computed, onMounted} from 'vue'
import api, { errorMessage } from '../api.js'
import PortalLayout from '@/layouts/PortalLayout.vue';
import SummaryCards from '@/components/common/SummaryCards.vue';
import MessageBox from '@/components/common/MessageBox.vue';
import QuickActions from '@/components/dashboard/QuickActions.vue';
import ChartCard from '@/components/common/ChartCard.vue';

const message = ref('')
const stats = ref({})
const reports = ref({})

onMounted(async () => {
    try{
        const response = await api.get('/admin/dashboard')
        stats.value = response.data
    } catch(error) {
        message.value = errorMessage(error)
    }

    try {
        const response = await api.get('/admin/reports')
        reports.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
})

const capitalize = (text) => text.charAt(0).toUpperCase() + text.slice(1)
const statusLabels = computed(() => Object.keys(reports.value.booking_status ?? {}).map(capitalize))
const statusValues = computed(() => Object.values(reports.value.booking_status ?? {}))
const examLabels = computed(() => (reports.value.exams ?? []).map(exam => exam.exam_name))
const examBookings = computed(() => (reports.value.exams ?? []).map(exam => exam.bookings))
const examAverages = computed(() => (reports.value.exams ?? []).map(exam => exam.average_percentage))

const adminStats = computed(() => [
    { title: 'Total Students', value: stats.value.total_students ?? 0, description: 'Resgitered students'},    { title: 'Total Examiners', value: stats.value.total_examiner ?? 0, description: 'Examiners in portal' },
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

<style scoped>
.charts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 20px;
    margin: 24px 0;
}
</style>
