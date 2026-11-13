<template>
    <PortalLayout
        title="Welcome to Examiner Dashboard!"
        description="Create slots, see booked students and evaluate them."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SummaryCards v-bind:cards="cards" />

        <QuickActions v-bind:actions="quickActions" />

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { errorMessage } from '../api'
import PortalLayout from '../layouts/PortalLayout.vue'
import SummaryCards from '../components/common/SummaryCards.vue'
import MessageBox from '../components/common/MessageBox.vue'
import QuickActions from '../components/dashboard/QuickActions.vue'

const message = ref('')
const stats = ref({})

onMounted(async () => {
    try {
        const response = await api.get('/examiner/dashboard')
        stats.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
})

const cards = computed(() => [
    { title: 'Assigned Exams', value: stats.value.total_assigned_exams ?? 0, description: 'Exams assigned to you' },
    { title: 'My Slots', value: stats.value.total_slots ?? 0, description: 'Slots you created' },
    { title: 'Booked Students', value: stats.value.total_booked_students ?? 0, description: 'Students booked in your slots' },
    { title: 'Pending Evaluations', value: stats.value.pending_evaluations ?? 0, description: 'Students yet to be evaluated' }
])

const quickActions = [
    { name: 'My Exams', description: 'See exams assigned to you', path: '/examiner/exams' },
    { name: 'Create Slot', description: 'Create a new exam slot', path: '/examiner/slots' },
    { name: 'Evaluate Students', description: 'Give marks to booked students', path: '/examiner/bookings' },
    { name: 'My Profile', description: 'Update your details', path: '/examiner/profile' }
]
</script>