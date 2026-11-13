<template>
    <PortalLayout
        title="Exam Details"
        description="Rubrics, examiners and status of this exam."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Exam Information">
            <div class="info-list">
                <p><b>Name:</b> {{ exam.exam_name }}</p>
                <p><b>Course:</b> {{ exam.course_id }}</p>
                <p><b>Type / Mode:</b> {{ exam.exam_type }} / {{ exam.exam_mode }}</p>
                <p><b>Duration:</b> {{ exam.duration }} minutes</p>
                <p><b>Max Marks:</b> {{ exam.max_marks }} (weighted: {{ exam.weighted_marks }})</p>
                <p><b>Slot creation:</b> {{ formatDate(exam.slot_created_start) }} to {{ formatDate(exam.slot_created_end) }}</p>
                <p><b>Booking:</b> {{ formatDate(exam.slot_booking_start) }} to {{ formatDate(exam.slot_booking_end) }}</p>
                <p><b>Slots / Bookings:</b> {{ exam.total_slots }} / {{ exam.total_bookings }}</p>
                <p><b>Status:</b> <StatusBadge v-if="exam.status" v-bind:status="exam.status" /></p>
            </div>

            <div class="toolbar" style="margin-top: 16px; margin-bottom: 0;">
                <button v-if="nextStatus" class="btn" v-on:click="changeStatus">
                    Move to "{{ nextStatus }}"
                </button>
                <button v-if="exam.status === 'Completed'" class="btn btn-secondary" v-on:click="publishResults">
                    Publish Results
                </button>
            </div>
        </SectionCard>

        <SectionCard title="Rubrics">
            <p class="muted" style="margin-bottom: 12px;">
                Total marks: {{ totalMarks }} / {{ exam.max_marks }} &nbsp;|&nbsp; Total weightage: {{ totalWeightage }} / 100
            </p>

            <DataTable v-bind:columns="rubricColumns" v-bind:rows="rubricRows">
                <template v-slot:actions="{ row }">
                    <button class="btn btn-small btn-danger" v-on:click="deleteRubric(row.id)">
                        Delete
                    </button>
                </template>
            </DataTable>

            <form v-on:submit.prevent="addRubric" style="margin-top: 20px;">
                <div class="form-grid">
                    <FormInput label="Criterion Name" name="criterion_name" v-model="rubricForm.criterion_name" />
                    <FormInput label="Maximum Marks" name="maximum_marks" type="number" v-model="rubricForm.maximum_marks" />
                    <FormInput label="Weightage (%)" name="weightage" type="number" v-model="rubricForm.weightage" />
                    <FormInput label="Description" name="description" v-model="rubricForm.description" placeholder="Optional" />
                </div>
                <button type="submit" class="btn">Add Rubric</button>
            </form>
        </SectionCard>

        <SectionCard title="Assign Examiner">
            <form class="toolbar" v-on:submit.prevent="assignExaminer">
                <select v-model="examinerId">
                    <option value="" disabled>Select examiner</option>
                    <option v-for="e in examiners" v-bind:key="e.examiner_id" v-bind:value="e.examiner_id">
                        {{ e.name }} ({{ e.department }})
                    </option>
                </select>
                <button type="submit" class="btn">Assign</button>
            </form>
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
import FormInput from '@/components/forms/FormInput.vue'

const route = useRoute()
const examId = route.params.id

const exam = ref({})
const examiners = ref([])
const examinerId = ref('')
const message = ref('')
const isError = ref(false)

const rubricColumns = ['Criterion', 'Max Marks', 'Weightage', 'Description', 'Actions']
const emptyRubric = { criterion_name: '', maximum_marks: '', weightage: '', description: '' }
const rubricForm = ref({ ...emptyRubric })

const statusFlow = ['Draft', 'Slot Creation', 'Booking Open', 'Closed', 'Completed']
const nextStatus = computed(() => statusFlow[statusFlow.indexOf(exam.value.status) + 1])

const rubricRows = computed(() =>
    (exam.value.rubrics || []).map(r => ({
        id: r.rubric_id,
        Criterion: r.criterion_name,
        'Max Marks': r.maximum_marks,
        Weightage: r.weightage,
        Description: r.description || '-'
    }))
)

const totalMarks = computed(() => (exam.value.rubrics || []).reduce((sum, r) => sum + r.maximum_marks, 0))
const totalWeightage = computed(() => (exam.value.rubrics || []).reduce((sum, r) => sum + r.weightage, 0))

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}
const fetchExam = async () => {
    try {
        const response = await api.get(`/admin/exams/${examId}`)
        exam.value = response.data
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const fetchExaminers = async () => {
    try {
        const response = await api.get('/admin/examiners', { params: { status: 'active' } })
        examiners.value = response.data.examiner_details
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const changeStatus = async () => {
    try {
        await api.put(`/admin/exams/${examId}/status`, { status: nextStatus.value })
        showMessage('Status updated')
        fetchExam()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const publishResults = async () => {
    try {
        const response = await api.post(`/admin/exams/${examId}/publish-results`)
        showMessage(`${response.data.message} (${response.data.published_count})`)
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const addRubric = async () => {
    try {
        await api.post(`/admin/exams/${examId}/rubrics`, rubricForm.value)
        showMessage('Rubric added')
        rubricForm.value = { ...emptyRubric }
        fetchExam()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const deleteRubric = async (rubricId) => {
    try {
        await api.delete(`/admin/rubrics/${rubricId}`)
        showMessage('Rubric deleted')
        fetchExam()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const assignExaminer = async () => {
    try {
        await api.post(`/admin/exams/${examId}/examiners`, { examiner_id: examinerId.value })
        showMessage('Examiner assigned')
        examinerId.value = ''
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(() => {
    fetchExam()
    fetchExaminers()
})

</script>