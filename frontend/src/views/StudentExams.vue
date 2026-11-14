<template>
    <PortalLayout
        title="My Exams"
        description="Exams of your course. Open a Booking Open exam to see its slots."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard title="Exams">

            <div class="toolbar">
                <input
                    v-model="searchQuery"
                    v-on:input="fetchExams"
                    type="text"
                    placeholder="Search exams..."
                    class="search-input"
                />
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <RouterLink
                        v-bind:to="`/student/exams/${row.id}`"
                        class="btn btn-small btn-secondary"
                    >
                        Details
                    </RouterLink>
                    <RouterLink
                        v-if="row.Status === 'Booking Open' && !row.booked"
                        v-bind:to="`/student/slots?exam_id=${row.id}`"
                        class="btn btn-small"
                    >
                        View Slots
                    </RouterLink>
                </template>
            </DataTable>

        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage, formatDate } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'

const rows = ref([])
const searchQuery = ref('')
const message = ref('')

const columns = ['Exam', 'Type', 'Mode', 'Duration', 'Max Marks', 'Booking Ends', 'Booked', 'Status', 'Actions']

const fetchExams = async () => {
    try {
        const response = await api.get('/student/exams', {
            params: { search: searchQuery.value }
        })
        rows.value = response.data.exams.map(e => ({
            id: e.exam_id,
            booked: e.already_booked,
            Exam: e.exam_name,
            Type: e.exam_type,
            Mode: e.exam_mode,
            Duration: `${e.duration} min`,
            'Max Marks': e.max_marks,
            'Booking Ends': formatDate(e.booking_end),
            Booked: e.already_booked ? 'Yes' : 'No',
            Status: e.status
        }))
    } catch (error) {
        message.value = errorMessage(error)
    }
}

onMounted(fetchExams)
</script>