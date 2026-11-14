<template>
    <PortalLayout
        title="Booked Students"
        description="Evaluate students once the exam is Closed. You can edit an evaluation until the admin publishes results."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Bookings">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="row.canEvaluate"
                        class="btn btn-small"
                        v-on:click="openForm(row, 'new')"
                    >
                        Evaluate
                    </button>
                    <button
                        v-else-if="row.canEdit"
                        class="btn btn-small btn-secondary"
                        v-on:click="openForm(row, 'edit')"
                    >
                        Edit Evaluation
                    </button>
                    <span v-else class="muted">-</span>
                </template>
            </DataTable>
        </SectionCard>

        <SectionCard
            v-if="selected"
            v-bind:title="`${mode === 'edit' ? 'Edit Evaluation' : 'Evaluate'}: ${selected.Student} (${selected.Exam})`"
        >
            <p v-if="mode === 'edit'" class="muted" style="margin-bottom: 12px;">
                Purane marks yahan nahi aate, isliye saare marks dobara bharne honge.
            </p>

            <form v-on:submit.prevent="submitForm">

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

                <button type="submit" class="btn">
                    {{ mode === 'edit' ? 'Update Evaluation' : 'Submit Evaluation' }}
                </button>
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
const mode = ref('new')       
const rubrics = ref([])
const marks = ref({})
const remarks = ref('')

const columns = ['Booking ID', 'Student', 'Exam', 'Slot Time', 'Booking Status', 'Evaluation', 'Actions']

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

// Evaluation column: Pending / Done / Published
const evaluationLabel = (b) => {
    if (!b.evaluated) return 'Pending'
    return b.evaluation_status === 'published' ? 'Published' : 'Done'
}

const fetchBookings = async () => {
    try {
        const response = await api.get('/examiner/bookings')
        rows.value = response.data.bookings.map(b => ({
            id: b.booking_id,
            examId: b.exam_id,
            evaluationId: b.evaluation_id,
            canEvaluate: b.can_evaluate,
            // published hone ke baad edit nahi ho sakta
            canEdit: b.evaluated && b.evaluation_status === 'completed',
            'Booking ID': b.booking_id,
            Student: b.student_name,
            Exam: b.exam_name,
            'Slot Time': formatDate(b.slot_start_time),
            'Booking Status': b.booking_status,
            Evaluation: evaluationLabel(b)
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const openForm = async (row, formMode) => {
    try {
        const response = await api.get(`/examiner/exams/${row.examId}/rubrics`)
        rubrics.value = response.data.rubrics
        marks.value = {}
        remarks.value = ''
        mode.value = formMode
        selected.value = row
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const submitForm = async () => {
    const payload = {
        remarks: remarks.value,
        marks: rubrics.value.map(r => ({
            rubric_id: r.rubric_id,
            marks_obtained: marks.value[r.rubric_id]
        }))
    }

    try {
        let response
        if (mode.value === 'edit') {
            response = await api.put(`/examiner/evaluations/${selected.value.evaluationId}`, payload)
            showMessage(`${response.data.message} (total: ${response.data.total_marks})`)
        } else {
            response = await api.post(`/examiner/bookings/${selected.value.id}/evaluate`, payload)
            showMessage(`${response.data.message} (${response.data.total_marks} / ${response.data.exam_max_marks})`)
        }
        selected.value = null
        fetchBookings()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchBookings)
</script>