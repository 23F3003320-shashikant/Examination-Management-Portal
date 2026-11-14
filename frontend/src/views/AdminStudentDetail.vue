<template>
    <PortalLayout
        title="Student Details"
        description="Student ki details, bookings aur published marks."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard v-bind:title="student.name || 'Student'">
            <div class="info-list">
                <p><b>Username:</b> {{ student.username }}</p>
                <p><b>Email:</b> {{ student.email_id }}</p>
                <p><b>Course:</b> {{ student.course_name }}</p>
                <p><b>Contact:</b> {{ student.contact_number || '-' }}</p>
                <p><b>Total Bookings:</b> {{ student.total_bookings }}</p>
                <p><b>Status:</b> <StatusBadge v-if="student.status" v-bind:status="student.status" /></p>
            </div>

            <div class="toolbar" style="margin-top: 16px; margin-bottom: 0;">
                <RouterLink to="/admin/students" class="btn btn-secondary">
                    Back to Students
                </RouterLink>
            </div>
        </SectionCard>

        <SectionCard title="Bookings">
            <DataTable v-bind:columns="columns" v-bind:rows="rows" />
        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api, { errorMessage, formatDate } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const route = useRoute()

const student = ref({})
const message = ref('')

const columns = ['Booking ID', 'Exam', 'Slot Time', 'Booking Status', 'Marks']

const rows = computed(() =>
    (student.value.bookings || []).map(b => ({
        'Booking ID': b.booking_id,
        Exam: b.exam_name,
        'Slot Time': formatDate(b.slot_start_time),
        'Booking Status': b.status,
        Marks: b.total_marks ?? 'Not published'
    }))
)

onMounted(async () => {
    try {
        const response = await api.get(`/admin/students/${route.params.id}`)
        student.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
})
</script>