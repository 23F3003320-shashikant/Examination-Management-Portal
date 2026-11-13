<template>
    <PortalLayout
        title="Exam Slots"
        description="All slots created by examiners."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard title="Slots">

            <div class="toolbar">
                <select v-model="status" v-on:change="fetchSlots">
                    <option value="">All status</option>
                    <option value="available">available</option>
                    <option value="full">full</option>
                    <option value="completed">completed</option>
                    <option value="cancelled">cancelled</option>
                </select>
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows" />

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
const status = ref('')
const message = ref('')

const columns = ['Slot ID', 'Exam', 'Examiner', 'Start', 'End', 'Booked', 'Seats Left', 'Status']

const fetchSlots = async () => {
    try {
        const response = await api.get('/admin/slots', { params: { status: status.value } })
        rows.value = response.data.slots.map(s => ({
            'Slot ID': s.slot_id,
            Exam: s.exam_name,
            Examiner: s.examiner_name,
            Start: formatDate(s.slot_start_time),
            End: formatDate(s.slot_end_time),
            Booked: `${s.booked_count} / ${s.maximum_students}`,
            'Seats Left': s.available_seats,
            Status: s.status
        }))
    } catch (error) {
        message.value = errorMessage(error)
    }
}

onMounted(fetchSlots)

</script>