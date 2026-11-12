
<template>
    <div class="dashboard-layout">

        <Sidebar v-bind:menu-items="adminMenu" />

        <main class="dashboard-content">

            <Topbar
                user-name="Admin"
                user-id="ADM001"
            />

            <WelcomeBanner
                title="Manage Students"
                description="View, search and manage registered students."
            />

            <SectionCard title="Student Management">

                <div class="student-actions">

                    <input
                        v-model="searchQuery"
                        v-on:input="fetchStudents"
                        type="text"
                        placeholder="Search students..."
                        class="search-input"
                    />

                </div>

                <DataTable
                    v-bind:columns="studentColumns"
                    v-bind:rows="studentRows"
                />

            </SectionCard>

        </main>

    </div>
</template>

<script setup>
import Sidebar from '../components/common/Sidebar.vue'
import Topbar from '../components/common/Topbar.vue'
import SectionCard from '../components/common/SectionCard.vue'
import WelcomeBanner from '../components/dashboard/WelcomeBanner.vue'
import DataTable from '../components/common/DataTable.vue'

import { ref, onMounted } from 'vue'
import axios from 'axios'

const studentRows = ref([])
const searchQuery = ref('')

const fetchStudents = async () => {
    try {
        const response = await axios.get(
            'http://127.0.0.1:5000/admin/students', {
                headers: {
                    Authorization: `Bearer ${localStorage.getItem('token')}`
                },
                params: {
                    search: searchQuery.value
                }
            }
        )

        studentRows.value = response.data.students.map(student => ({
            'Student ID': student.student_id,
            Name: student.name,
            Email: student.email_id,
            Course: student.course_name,
            Status: student.status
        }))

    } catch (error) {
        console.log(error.response?.data || error.message)
    }
}

onMounted(() => {
    fetchStudents()
})

const adminMenu = [
    { name: 'Dashboard', path: '/admin/dashboard' },
    { name: 'Students', path: '/admin/students' },
    { name: 'Examiners', path: '/admin/examiners' },
    { name: 'Courses', path: '/admin/courses' },
    { name: 'Exams', path: '/admin/exams' },
    { name: 'Rubrics', path: '/admin/rubrics' },
    { name: 'Exam Slots', path: '/admin/slots' }
]

const studentColumns = [
    'Student ID',
    'Name',
    'Email',
    'Course',
    'Status'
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

.student-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    margin-bottom: 20px;
}

.search-input {
    width: 300px;
    padding: 10px 14px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    outline: none;
}

.search-input:focus {
    border-color: #2563eb;
}

@media (max-width: 768px) {

    .dashboard-layout {
        flex-direction: column;
    }

    .student-actions {
        flex-direction: column;
        align-items: stretch;
    }

    .search-input {
        width: 100%;
        box-sizing: border-box;
    }

}

</style>
