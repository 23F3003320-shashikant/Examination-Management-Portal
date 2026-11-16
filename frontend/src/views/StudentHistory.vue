<template>
    <PortalLayout
        title="Booking History"
        description="All your bookings. You can cancel before the booking deadline."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="My Bookings">
            <button class="btn" v-bind:disabled="exporting" v-on:click="exportHistory">
                {{ exporting ? 'Sending...' : 'Export History (CSV)' }}
            </button>
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="row['Booking Status'] === 'booked'"
                        class="btn btn-small btn-danger"
                        v-on:click="cancelId = row.id"
                    >
                        Cancel
                    </button>
                    <span v-else class="muted">-</span>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="cancelId"
            title="Cancel Booking"
            message="Are you sure you want to cancel this booking?"
            v-on:cancel="cancelId = null"
            v-on:confirm="cancelBooking"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage, formatDate } from '@/api'
import PortalLayout from '../layouts/PortalLayout.vue'
import SectionCard from '../components/common/SectionCard.vue'
import DataTable from '../components/common/DataTable.vue'
import MessageBox from '../components/common/MessageBox.vue'
import ConfirmDialog from '../components/forms/ConfirmDialog.vue'

const rows = ref([])
const exporting = ref(false)
const message = ref('')
const isError = ref(false)
const cancelId = ref(null)

const columns = ['Exam', 'Examiner', 'Slot Time', 'Booked On', 'Booking Status', 'Actions']

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchBookings = async () => {
    try {
        const response = await api.get('/student/bookings')
        rows.value = response.data.bookings.map(b => ({
            id: b.booking_id,
            Exam: b.exam_name,
            Examiner: b.examiner_name,
            'Slot Time': formatDate(b.slot_start_time),
            'Booked On': formatDate(b.booking_date),
            'Booking Status': b.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const cancelBooking = async () => {
    try {
        await api.delete(`/student/bookings/${cancelId.value}`)
        showMessage('Booking cancelled')
        fetchBookings()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    cancelId.value = null
}

const exportHistory = async () => {
    exporting.value = true
    try {
        const response = await api.post('/student/export')
        showMessage(response.data.message)
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    exporting.value = false
}

onMounted(fetchBookings)
</script>