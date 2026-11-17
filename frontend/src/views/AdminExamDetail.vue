<template>
    <PortalLayout
        title="Exam Details"
        description="Edit exam, manage rubrics, assign examiners and change status."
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
                <p><b>Instructions:</b> {{ exam.instructions || '-' }}</p>
            </div>

            <div class="toolbar" style="margin-top: 16px; margin-bottom: 0;">
                <button class="btn btn-secondary" v-on:click="startEditExam">
                    Edit Exam
                </button>
                <button v-if="nextStatus" class="btn" v-on:click="changeStatus">
                    Move to "{{ nextStatus }}"
                </button>
                <button v-if="exam.status === 'Completed'" class="btn btn-secondary" v-on:click="publishResults">
                    Publish Results
                </button>
            </div>
        </SectionCard>

        <!-- Edit exam form -->
        <SectionCard v-if="editingExam" title="Edit Exam">
            <p v-if="locked" class="muted" style="margin-bottom: 12px;">
                Is exam ki bookings ho chuki hain, isliye Max Marks aur dates ab nahi badal sakte.
            </p>

            <form v-on:submit.prevent="saveExam">
                <div class="form-grid">
                    <FormInput label="Exam Name" name="exam_name" v-model="examForm.exam_name" />
                    <FormSelect label="Exam Type" name="exam_type" v-model="examForm.exam_type" v-bind:options="typeOptions" />
                    <FormSelect label="Exam Mode" name="exam_mode" v-model="examForm.exam_mode" v-bind:options="modeOptions" />
                    <FormInput label="Duration (minutes)" name="duration" type="number" v-model="examForm.duration" />
                    <FormInput label="Weighted Marks" name="weighted_marks" type="number" v-model="examForm.weighted_marks" />
                    <FormInput label="Instructions" name="Instructions" type="text" v-model="examForm.instructions" />
                    

                    <template v-if="!locked">
                        <FormInput label="Max Marks" name="max_marks" type="number" v-model="examForm.max_marks" />
                        <FormInput label="Slot Creation Start" name="slot_created_start" type="datetime-local" v-model="examForm.slot_created_start" />
                        <FormInput label="Slot Creation End" name="slot_created_end" type="datetime-local" v-model="examForm.slot_created_end" />
                        <FormInput label="Booking Start" name="slot_booking_start" type="datetime-local" v-model="examForm.slot_booking_start" />
                        <FormInput label="Booking End" name="slot_booking_end" type="datetime-local" v-model="examForm.slot_booking_end" />
                    </template>
                </div>

                <button type="submit" class="btn">Save Changes</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="editingExam = false">
                    Cancel
                </button>
            </form>
        </SectionCard>

        <SectionCard title="Rubrics">
            <p class="muted" style="margin-bottom: 12px;">
                Total marks: {{ totalMarks }} / {{ exam.max_marks }} &nbsp;|&nbsp; Total weightage: {{ totalWeightage }} / 100
            </p>

            <DataTable v-bind:columns="rubricColumns" v-bind:rows="rubricRows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="canEditRubric"
                        class="btn btn-small btn-secondary"
                        v-on:click="startEditRubric(row)"
                    >
                        Edit
                    </button>
                    <button class="btn btn-small btn-danger" v-on:click="deleteRubric(row.id)">
                        Delete
                    </button>
                </template>
            </DataTable>

            <form v-on:submit.prevent="saveRubric" style="margin-top: 20px;">
                <p style="margin-bottom: 12px;"><b>{{ editingRubricId ? 'Edit Rubric' : 'Add Rubric' }}</b></p>

                <div class="form-grid">
                    <FormInput label="Criterion Name" name="criterion_name" v-model="rubricForm.criterion_name" />
                    <FormInput label="Maximum Marks" name="maximum_marks" type="number" v-model="rubricForm.maximum_marks" />
                    <FormInput label="Weightage (%)" name="weightage" type="number" v-model="rubricForm.weightage" />
                    <FormInput label="Description" name="description" v-model="rubricForm.description" placeholder="Optional" />
                </div>

                <button type="submit" class="btn">
                    {{ editingRubricId ? 'Update Rubric' : 'Add Rubric' }}
                </button>
                <button v-if="editingRubricId" type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="cancelRubricEdit">
                    Cancel
                </button>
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
            <p class="muted">
                Examiner ko exam se hatana ho to Examiners page par uska Details kholo.
            </p>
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
import FormSelect from '@/components/forms/FormSelect.vue'

const route = useRoute()
const examId = route.params.id

const exam = ref({})
const examiners = ref([])
const examinerId = ref('')
const message = ref('')
const isError = ref(false)

// ---- Edit exam ----
const editingExam = ref(false)
const examForm = ref({})
const typeOptions = ['Viva', 'Practical', 'Project Demo', 'Assessment'].map(t => ({ value: t, label: t }))
const modeOptions = [{ value: 'online', label: 'Online' }, { value: 'offline', label: 'Offline' }]

const locked = computed(() => (exam.value.total_bookings || 0) > 0)

// ---- Rubrics ----
const rubricColumns = ['Criterion', 'Max Marks', 'Weightage', 'Description', 'Actions']
const emptyRubric = { criterion_name: '', maximum_marks: '', weightage: '', description: '' }
const rubricForm = ref({ ...emptyRubric })
const editingRubricId = ref(null)

 const canEditRubric = computed(() => ['Draft', 'Slot Creation'].includes(exam.value.status))

const statusFlow = ['Draft', 'Slot Creation', 'Booking Open', 'Closed', 'Completed']
const nextStatus = computed(() => statusFlow[statusFlow.indexOf(exam.value.status) + 1])

const rubricRows = computed(() =>
    (exam.value.rubrics || []).map(r => ({
        id: r.rubric_id,
        rawDescription: r.description || '',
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

// ---------- Edit exam ----------
const startEditExam = () => {
    const e = exam.value
    examForm.value = {
        exam_name: e.exam_name,
        exam_type: e.exam_type,
        exam_mode: e.exam_mode,
        instructions: e.instructions || '',
        duration: e.duration,
        weighted_marks: e.weighted_marks,
        max_marks: e.max_marks,
        slot_created_start: (e.slot_created_start || '').slice(0, 16),
        slot_created_end: (e.slot_created_end || '').slice(0, 16),
        slot_booking_start: (e.slot_booking_start || '').slice(0, 16),
        slot_booking_end: (e.slot_booking_end || '').slice(0, 16)
    }
    editingExam.value = true
}

const saveExam = async () => {
    const f = examForm.value
    const payload = {
        exam_name: f.exam_name,
        exam_type: f.exam_type,
        exam_mode: f.exam_mode,
        instructions: f.instructions,
        duration: f.duration,
        weighted_marks: f.weighted_marks
    }

    if (!locked.value) {
        payload.max_marks = f.max_marks
        payload.slot_created_start = f.slot_created_start
        payload.slot_created_end = f.slot_created_end
        payload.slot_booking_start = f.slot_booking_start
        payload.slot_booking_end = f.slot_booking_end
    }

    try {
        await api.put(`/admin/exams/${examId}`, payload)
        showMessage('Exam updated')
        editingExam.value = false
        fetchExam()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

// ---------- Rubrics ----------
const startEditRubric = (row) => {
    editingRubricId.value = row.id
    rubricForm.value = {
        criterion_name: row.Criterion,
        maximum_marks: row['Max Marks'],
        weightage: row.Weightage,
        description: row.rawDescription
    }
}

const cancelRubricEdit = () => {
    editingRubricId.value = null
    rubricForm.value = { ...emptyRubric }
}

const saveRubric = async () => {
    try {
        if (editingRubricId.value) {
            await api.put(`/admin/rubrics/${editingRubricId.value}`, rubricForm.value)
            showMessage('Rubric updated')
        } else {
            await api.post(`/admin/exams/${examId}/rubrics`, rubricForm.value)
            showMessage('Rubric added')
        }
        cancelRubricEdit()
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