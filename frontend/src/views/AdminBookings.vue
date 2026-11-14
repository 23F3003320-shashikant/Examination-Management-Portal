<template>
    <PortalLayout
        title="Bookings"
        description="All slot bookings made by students. You can move a booking to another slot of the same exam."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Bookings">

            <div class="toolbar">
                <input
                    v-model="searchQuery"
                    v-on:input="fetchBookings"
                    type="text"
                    placeholder="Search by student or exam..."
                    class="search-input"
                />
                <select v-model="status" v-on:change="fetchBookings">
                    <option value="">All status</option>
                    <option value="booked">booked</option>
                    <option value="completed">completed</option>
                    <option value="cancelled">cancelled</option>
                </select>
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="row['Booking Status'] === 'booked'"
                        class="btn btn-small"
                        v-on:click="openMove(row)"
                    >
                        Move Slot
                    </button>
                    <span v-else class="muted">-</span>
                </template>
            </DataTable>

        </SectionCard>

        <!-- Move booking form -->
        <SectionCard v-if="selected" v-bind:title="`Move ${selected.Student}'s booking (${selected.Exam})`">
            <p v-if="slotOptions.length === 0" class="muted">
                Is exam ka koi aur available slot nahi hai.
            </p>

            <form v-else v-on:submit.prevent="moveBooking">
                <FormSelect label="New Slot" name="new_slot_id" v-model="newSlotId" v-bind:options="slotOptions" placeholder="Select slot" />
                <button type="submit" class="btn">Move</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="selected = null">Cancel</button>
            </form>

            <button v-if="slotOptions.length === 0" class="btn btn-secondary" style="margin-top: 12px;" v-on:click="selected = null">
                Close
            </button>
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
import FormSelect from '@/components/forms/FormSelect.vue'

const rows = ref([])
const searchQuery = ref('')
const status = ref('')
const message = ref('')
const isError = ref(false)

const selected = ref(null)
const slotOptions = ref([])
const newSlotId = ref('')

const columns = ['Booking ID', 'Student', 'Exam', 'Examiner', 'Slot Time', 'Booking Status', 'Actions']

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchBookings = async () => {
    try {
        const response = await api.get('/admin/bookings', {
            params: { search: searchQuery.value, status: status.value }
        })
        rows.value = response.data.bookings.map(b => ({
            id: b.booking_id,
            examId: b.exam_id,
            slotId: b.slot_id,
            'Booking ID': b.booking_id,
            Student: b.student_name,
            Exam: b.exam_name,
            Examiner: b.examiner_name,
            'Slot Time': formatDate(b.slot_start_time),
            'Booking Status': b.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

// same exam ke available slots laao, current slot chhodkar
const openMove = async (row) => {
    try {
        const response = await api.get('/admin/slots', {
            params: { exam_id: row.examId, status: 'available' }
        })
        slotOptions.value = response.data.slots
            .filter(s => s.slot_id !== row.slotId)
            .map(s => ({
                value: s.slot_id,
                label: `Slot #${s.slot_id} | ${formatDate(s.slot_start_time)} | ${s.examiner_name} | ${s.available_seats} seats left`
            }))
        newSlotId.value = ''
        selected.value = row
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const moveBooking = async () => {
    try {
        await api.put(`/admin/bookings/${selected.value.id}/reschedule`, { new_slot_id: newSlotId.value })
        showMessage('Booking moved to the new slot')
        selected.value = null
        fetchBookings()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchBookings)
</script>