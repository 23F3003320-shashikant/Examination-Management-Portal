<template>
    <PortalLayout
        title="My Exams"
        description="Exams assigned to you by the admin."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard title="Assigned Exams">
            <DataTable v-bind:columns="columns" v-bind:rows="rows" />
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

const columns = ['Exam', 'Type', 'Mode', 'My Slots', 'Booked Students', 'Status']

onMounted(async () => {
    try {
        const response = await api.get('/examiner/exams')
        rows.value = response.data.exams.map(e => ({
            Exam: e.exam_name,
            Type: e.exam_type,
            Mode: e.exam_mode,
            'My Slots': e.slot_count,
            'Booked Students': e.booked_students,
            Status: e.status
        }))
    } catch (error) {
        message.value = errorMessage(error)
    }
})
</script>