<template>
    <PortalLayout title="My Exams" description="Exams assigned to you by the admin.">

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Assigned Exams">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button v-if="row.Status === 'Closed'" class="btn" v-on:click="markCompleted(row)">
                        Mark Completed
                    </button>
                </template>
            </DataTable>
        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage } from '../api'
import PortalLayout from '../layouts/PortalLayout.vue'
import SectionCard from '../components/common/SectionCard.vue'
import DataTable from '../components/common/DataTable.vue'
import MessageBox from '../components/common/MessageBox.vue'

const rows = ref([])
const message = ref('')
const isError = ref(true)

const columns = ['Exam', 'Type', 'Mode', 'My Slots', 'Booked Students', 'Status', 'Actions']

const loadExams = async () => {
    try {
        const response = await api.get('/examiner/exams')
        rows.value = response.data.exams.map(e => ({
            id: e.exam_id,
            Exam: e.exam_name,
            Type: e.exam_type,
            Mode: e.exam_mode,
            'My Slots': e.slot_count,
            'Booked Students': e.booked_students,
            Status: e.status
        }))
    } catch (error) {
        isError.value = true
        message.value = errorMessage(error)
    }
}

const markCompleted = async (row) => {
    if (!confirm(`Mark "${row.Exam}" as Completed?`)) return
    try {
        await api.put(`/examiner/exams/${row.id}/status`, { status: 'Completed' })
        isError.value = false
        message.value = 'Exam marked as completed'
        await loadExams()
    } catch (error) {
        isError.value = true
        message.value = errorMessage(error)
    }
}

onMounted(loadExams)
</script>