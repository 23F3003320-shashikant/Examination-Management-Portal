<template>
    <PortalLayout
        title="Exam Details"
        description="Exam ke rubrics aur booking dates dekho, phir slot book karo."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard v-bind:title="exam.exam_name || 'Exam'">
            <div class="info-list">
                <p><b>Type / Mode:</b> {{ exam.exam_type }} / {{ exam.exam_mode }}</p>
                <p><b>Duration:</b> {{ exam.duration }} minutes</p>
                <p><b>Max Marks:</b> {{ exam.max_marks }} (weighted: {{ exam.weighted_marks }})</p>
                <p><b>Booking:</b> {{ formatDate(exam.booking_start) }} to {{ formatDate(exam.booking_end) }}</p>
                <p><b>Status:</b> <StatusBadge v-if="exam.status" v-bind:status="exam.status" /></p>
                <p v-if="exam.already_booked"><b>Aapne is exam ka slot book kar liya hai.</b></p>
                <p v-if="exam.instructions"><b>Instructions:</b> {{ exam.instructions }}</p>
            </div>

            <div class="toolbar" style="margin-top: 16px; margin-bottom: 0;">
                <RouterLink
                    v-if="exam.status === 'Booking Open' && !exam.already_booked"
                    v-bind:to="`/student/slots?exam_id=${exam.exam_id}`"
                    class="btn"
                >
                    View Slots
                </RouterLink>
                <RouterLink to="/student/exams" class="btn btn-secondary">
                    Back to Exams
                </RouterLink>
            </div>
        </SectionCard>

        <SectionCard title="Evaluation Rubrics">
            <DataTable v-bind:columns="columns" v-bind:rows="rubricRows" />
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

const exam = ref({})
const message = ref('')

const columns = ['Criterion', 'Max Marks', 'Weightage', 'Description']

const rubricRows = computed(() =>
    (exam.value.rubrics || []).map(r => ({
        Criterion: r.criterion_name,
        'Max Marks': r.maximum_marks,
        Weightage: r.weightage,
        Description: r.description || '-'
    }))
)

onMounted(async () => {
    try {
        const response = await api.get(`/student/exams/${route.params.id}`)
        exam.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
})
</script>