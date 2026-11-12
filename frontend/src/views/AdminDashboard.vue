<template>
    <div class="dashboard-layout">

        <Sidebar v-bind:menu-items="adminMenu" />

        <!-- Main Dashboard Content -->
        <main class="dashboard-content">

            <Topbar
                user-name="Admin"
                user-id="ADM001"
            />

            <WelcomeBanner
                title="Welcome to Admin Dashboard!"
                description="Manage students, examiners, courses, examinations and monitor portal activities."
            />
            <SummaryCards v-bind:cards="adminStats" />

            <RecentActivities
                v-bind:columns="activityColumns"
                v-bind:rows="activityRows"
            />
            <QuickActions
            v-bind:actions="quickActions" />

        </main>

    </div>
</template>
<script setup>
import Sidebar from "@/components/common/Sidebar.vue"
import Topbar from "@/components/common/Topbar.vue"
import SummaryCards from "@/components/common/SummaryCards.vue"
import WelcomeBanner from "@/components/dashboard/WelcomeBanner.vue"
import RecentActivities from "@/components/dashboard/RecentActivities.vue"
import QuickActions from "@/components/dashboard/QuickActions.vue"

const adminMenu = [
    { name: 'Dashboard', path: '/admin/dashboard' },
    { name: 'Students', path: '/admin/students' },
    { name: 'Examiners', path: '/admin/examiners' },
    { name: 'Courses', path: '/admin/courses' },
    { name: 'Exams', path: '/admin/exams' },
    { name: 'Rubrics', path: '/admin/rubrics' },
    { name: 'Exam Slots', path: '/admin/slots' }
]

const adminStats = [
    {
        title: 'Total Students',
        value: 120,
        description: 'Registered students'
    },
    {
        title: 'Total Examiners',
        value: 15,
        description: 'Active examiners'
    },
    {
        title: 'Total Courses',
        value: 12,
        description: 'Available courses'
    },
    {
        title: 'Total Exams',
        value: 25,
        description: 'Created examinations'
    }
]

const activityColumns = [
    'Activity',
    'User',
    'Date',
    'Status'
]

const activityRows = [
    {
        Activity: 'New Student Registered',
        User: 'Rahul Sharma',
        Date: '12 Nov 2026',
        Status: 'Confirmed'
    },
    {
        Activity: 'New Examiner Added',
        User: 'Priya Verma',
        Date: '11 Nov 2026',
        Status: 'Confirmed'
    },
    {
        Activity: 'New Exam Created',
        User: 'Admin',
        Date: '10 Nov 2026',
        Status: 'Pending'
    },
    {
        Activity: 'Exam Slot Scheduled',
        User: 'Admin',
        Date: '09 Nov 2026',
        Status: 'Confirmed'
    }
]

const quickActions = [
    {
        name: 'Add Student',
        description: 'Register a new student',
        path: '/admin/students'
    },
    {
        name: 'Add Examiner',
        description: 'Create an examiner account',
        path: '/admin/examiners'
    },
    {
        name: 'Manage Courses',
        description: 'Create and update courses',
        path: '/admin/courses'
    },
    {
        name: 'Create Exam',
        description: 'Schedule a new examination',
        path: '/admin/exams'
    }
]
</script>

<style scoped>
.dashboard-layout {
    display: flex;
    min-height: 100vh;
}

.dashboard-content {
    flex: 1;
    padding: 0;
    background-color: #f0f5ff;
}

/* Responsive Design */
@media (max-width: 768px) {
    .dashboard-layout {
        flex-direction: column;
    }
}
</style>