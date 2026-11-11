<template>
    <div class="dashboard-layout">

        <Sidebar :menu-items="studentMenu" />

        <main class="dashboard-content">

            <Topbar
                user-name="Shashikant"
                user-id="STU001"
            />

            <section class="welcome-banner">

                <div class="welcome-text">
                    <h1>Welcome to Your Dashboard!</h1>
                    <p>
                        Manage your examinations, book slots
                        and track your academic progress.
                    </p>
                </div>

            </section>

        </main>

    </div>
</template>

<script setup>
import Sidebar from '../components/common/Sidebar.vue'
import Topbar from '../components/common/Topbar.vue'

const studentMenu = [
    { name: 'Home', path: '/student/dashboard' },
    { name: 'Exams', path: '/student/exams' },
    { name: 'Slots', path: '/student/slots' },
    { name: 'History', path: '/student/history' },
    { name: 'Profile', path: '/student/profile' }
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
/* Welcome Banner */
.welcome-banner {
    background: linear-gradient(135deg, #2563eb, #1e40af);
    color: white;

    margin: 30px;
    padding: 30px;
    border-radius: 12px;
}

.welcome-text h1 {
    font-size: 26px;
    margin-bottom: 10px;
}

.welcome-text p {
    font-size: 14px;
    color: #dbeafe;
}
</style>