<template>
    <PortalLayout
        title="Welcome to Your Dashboard!"
        description="Manage your examinations, book slots and track your academic progress."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SummaryCards v-bind:cards="studentStats" />

        <UpcomingExams
            v-bind:columns="examColumns"
            v-bind:rows="upcomingRows"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted} from 'vue'
import api, { errorMessage, formatDate } from '../api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SummaryCards from '../components/common/SummaryCards.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import UpcomingExams from '../components/dashboard/UpcomingExams.vue'

const message = ref('')
const data = ref({ upcoming_bookings: [] })

onMounted( async () => {
    try {
        const response = await api.get('/student/dashboard')
        data.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
})

const studentStats = computed(() => [
    { title: 'Available Exams', value: data.value.available_exams ?? 0, description: 'Exams open for booking' },
    { title: 'Available Slots', value: data.value.available_slots ?? 0, description: 'Slots you can book' },
    { title: 'Upcoming Bookings', value: data.value.upcoming_bookings.length, description: 'Slots booked by you' },
    { title: 'Published Results', value: data.value.published_results ?? 0, description: 'Results you can view' }
])

const examColumns = ['Exam', 'Slot Time', 'Status']

const upcomingRows = computed(() => 
    data.value.upcoming_bookings.map(b => ({
        Exam: b.exam_name,
        'Slot Time': formatDate(b.slot_start_time),
        Status: 'Upcoming'
    }))
)

</script>