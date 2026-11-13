<template>
    <PortalLayout
        title="Booked Students"
        description="Evaluate students once the exam is Closed."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Bookings">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="row.canEvaluate"
                        class="btn btn-small"
                        v-on:click="openEvaluation(row)"
                    >
                        Evaluate
                    </button>
                    <span v-else class="muted">-</span>
                </template>
            </DataTable>
        </SectionCard>

        <!-- Evaluation form -->
        <SectionCard v-if="selected" v-bind:title="`Evaluate: ${selected.Student} (${selected.Exam})`">
            <form v-on:submit.prevent="submitEvaluation">

                <div v-for="r in rubrics" v-bind:key="r.rubric_id" class="form-group">
                    <label>{{ r.criterion_name }} (max {{ r.maximum_marks }})</label>
                    <input
                        v-model="marks[r.rubric_id]"
                        type="number"
                        min="0"
                        v-bind:max="r.maximum_marks"
                        step="0.5"
                        required
                    />
                </div>

                <div class="form-group">
                    <label>Remarks (optional)</label>
                    <input v-model="remarks" type="text" maxlength="255" />
                </div>

                <button type="submit" class="btn">Submit Evaluation</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="selected = null">
                    Cancel
                </button>

            </form>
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
const message = ref('')
const isError = ref(false)

const selected = ref(null)
const rubrics = ref([])
const marks = ref({})
const remarks = ref('')

const columns = ['Booking ID', 'Student', 'Exam', 'Slot Time', 'Booking Status', 'Evaluation', 'Actions']

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchBookings = async () => {
    try {
        const response = await api.get('/examiner/bookings')
        rows.value = response.data.bookings.map(b => ({
            id: b.booking_id,
            examId: b.exam_id,
            canEvaluate: b.can_evaluate,
            'Booking ID': b.booking_id,
            Student: b.student_name,
            Exam: b.exam_name,
            'Slot Time': formatDate(b.slot_start_time),
            'Booking Status': b.booking_status,
            Evaluation: b.evaluated ? 'Done' : 'Pending'
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const openEvaluation = async (row) => {
    try {
        const response = await api.get(`/examiner/exams/${row.examId}/rubrics`)
        rubrics.value = response.data.rubrics
        marks.value = {}
        remarks.value = ''
        selected.value = row
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const submitEvaluation = async () => {
    const payload = {
        remarks: remarks.value,
        marks: rubrics.value.map(r => ({
            rubric_id: r.rubric_id,
            marks_obtained: marks.value[r.rubric_id]
        }))
    }

    try {
        const response = await api.post(`/examiner/bookings/${selected.value.id}/evaluate`, payload)
        showMessage(`${response.data.message} (${response.data.total_marks} / ${response.data.exam_max_marks})`)
        selected.value = null
        fetchBookings()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchBookings)
</script>