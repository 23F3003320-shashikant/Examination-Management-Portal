<template>
    <div class="dashboard-layout">

        <Sidebar :menu-items="studentMenu" />

        <main class="dashboard-content">

            <Topbar
                user-name="Shashikant"
                user-id="STU001"
            />

            <WelcomeBanner
                title="Welcome to Your Dashboard!"
                description="Manage your examinations, book slots and track your academic progress."
            />

            <SummaryCards
                v-bind:cards="studentStats"
            />
            <UpcomingExams
                v-bind:columns="examColumns"
                v-bind:rows="upcomingExamRows"
            />
            <RecentBookings
                v-bind:columns="bookingColumns"
                v-bind:rows="recentBookingRows"
            />

        </main>

    </div>
</template>

<script setup>
import Sidebar from '../components/common/Sidebar.vue'
import Topbar from '../components/common/Topbar.vue'
import SummaryCards from '../components/common/SummaryCards.vue'
import WelcomeBanner from '../components/dashboard/WelcomeBanner.vue'
import UpcomingExams from '../components/dashboard/UpcomingExams.vue'
import RecentBookings from '../components/dashboard/RecentBookings.vue'

const studentMenu = [
    { name: 'Home', path: '/student/dashboard' },
    { name: 'Exams', path: '/student/exams' },
    { name: 'Slots', path: '/student/slots' },
    { name: 'History', path: '/student/history' },
    { name: 'Profile', path: '/student/profile' }
]

const studentStats = [
    {
        title: 'Total Exams',
        value: 8,
        description: 'Exams available'
    },
    {
        title: 'Upcoming Exams',
        value: 3,
        description: 'Exams remaining'
    },
    {
        title: 'Booked Slots',
        value: 5,
        description: 'Slots booked'
    },
    {
        title: 'Completed Exams',
        value: 4,
        description: 'Exams completed'
    }
]

const examColumns = [
    'Exam',
    'Course',
    'Date',
    'Status'
]

const upcomingExamRows = [
    {
        Exam: 'Python Programming',
        Course: 'BSCS1001',
        Date: '20 Nov 2026',
        Status: 'Upcoming'
    },
    {
        Exam: 'Mathematics',
        Course: 'BSMA1001',
        Date: '25 Nov 2026',
        Status: 'Upcoming'
    },
    {
        Exam: 'Statistics',
        Course: 'BSMA1002',
        Date: '28 Nov 2026',
        Status: 'Upcoming'
    }
]

const bookingColumns = [
    'Exam',
    'Slot',
    'Booking Status'
]

const recentBookingRows = [
    {
        Exam: 'Python Programming',
        Slot: '20 Nov, 10 AM',
        'Booking Status': 'Confirmed'
    },
    {
        Exam: 'Mathematics',
        Slot: '25 Nov, 2 PM',
        'Booking Status': 'Pending'
    },
    {
        Exam: 'Statistics',
        Slot: '28 Nov, 11 AM',
        'Booking Status': 'Confirmed'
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

@media (max-width: 768px) {
    .dashboard-layout {
        flex-direction: column;
    }
}
</style>