<template>
    <PortalLayout
        title="Manage Students"
        description="View, search and manage registered students."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Student Management">

            <div class="toolbar">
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
            >
                <template v-slot:actions="{ row }">
                <RouterLink v-bind:to="`/admin/students/${row.id}`" class="btn btn-small btn-secondary" >
                    Details
                </RouterLink>
                    <button
                        class="btn btn-small"
                        v-bind:class="{ 'btn-danger': row.Status === 'active' }"
                        v-on:click="toggleStatus(row)"
                    >
                        {{ row.Status === 'active' ? 'Deactivate' : 'Activate' }}
                    </button>
                </template>
            </DataTable>

        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage } from '../api'
import PortalLayout from '@/layouts/PortalLayout.vue';
import SectionCard from '@/components/common/SectionCard.vue';
import DataTable from '@/components/common/DataTable.vue';
import MessageBox from '@/components/common/MessageBox.vue';


const studentRows = ref([])
const searchQuery = ref('')
const message = ref('')
const isError = ref(false)

const studentColumns = ['Student ID', 'Name', 'Email', 'Course', 'Status', 'Actions']

const fetchStudents = async () => {
    try {
        const response = await api.get('/admin/students', {
            params: {search: searchQuery.value }
        })

        studentRows.value =  response.data.students.map(student => ({
            id: student.student_id,
            'Student ID': student.student_id,
            Name: student.name,
            Email: student.email_id,
            Course: student.course_name,
            Contact: student.Contact_number || '-',
            Status: student.status
        }))
    } catch (error) {
        message.value = errorMessage(error)
        isError.value = true
    }
}

const toggleStatus = async (row) => {
    const newStatus = row.Status === 'active' ? 'inactive': 'active'
    try {
        await api.put(`/admin/students/${row.id}/status`, { status: newStatus })
        message.value = `Student is now ${newStatus}`
        isError.value = false
        fetchStudents()
    } catch (error) {
        message.value = errorMessage(error)
        isError.value = true
    }
}

onMounted(fetchStudents)


</script>