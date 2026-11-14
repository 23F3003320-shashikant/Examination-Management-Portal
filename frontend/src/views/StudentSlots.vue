<template>
    <PortalLayout
        title="Available Slots"
        description="Book one slot per exam."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Slots">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="!row.booked"
                        class="btn btn-small"
                        v-on:click="bookSlot(row.id)"
                    >
                        Book
                    </button>
                    <span v-else class="muted">Already booked</span>
                </template>
            </DataTable>
        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api, { errorMessage, formatDate } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'

const route = useRoute()

const rows = ref([])
const message = ref('')
const isError = ref(false)

const columns = ['Exam', 'Examiner', 'Start', 'End', 'Seats Left', 'Where', 'Actions']

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchSlots = async () => {
    try {
        const response = await api.get('/student/slots', {
            params: { exam_id: route.query.exam_id || '' }
        })
        rows.value = response.data.slots.map(s => ({
            id: s.slot_id,
            booked: s.already_booked,
            Exam: s.exam_name,
            Examiner: s.examiner_name,
            Start: formatDate(s.slot_start_time),
            End: formatDate(s.slot_end_time),
            'Seats Left': s.available_seats,
            Where: s.center || s.meeting_link || '-'
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const bookSlot = async (slotId) => {
    try {
        await api.post('/student/bookings', { slot_id: slotId })
        showMessage('Slot booked successfully')
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchSlots)
</script>