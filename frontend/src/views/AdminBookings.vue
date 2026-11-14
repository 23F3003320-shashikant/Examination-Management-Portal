<template>
    <PortalLayout
        title="Bookings"
        description="All slot bookings made by students."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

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
const searchQuery = ref('')
const status = ref('')
const message = ref('')

const columns = ['Booking ID', 'Student', 'Exam', 'Examiner', 'Slot Time', 'Booking Status']

const fetchBookings = async () => {
    try {
        const response = await api.get('/admin/bookings', {
            params: { search: searchQuery.value, status: status.value }
        })
        rows.value = response.data.bookings.map(b => ({
            'Booking ID': b.booking_id,
            Student: b.student_name,
            Exam: b.exam_name,
            Examiner: b.examiner_name,
            'Slot Time': formatDate(b.slot_start_time),
            'Booking Status': b.status
        }))
    } catch (error) {
        message.value = errorMessage(error)
    }
}

onMounted(fetchBookings)
</script>