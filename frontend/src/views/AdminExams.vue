<template>
    <PortalLayout
        title="Manage Exams"
        description="Create exams, then open an exam to add rubrics, assign examiners and change its status."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Create New Exam">
            <form v-on:submit.prevent="createExam">
                <div class="form-grid">
                    <FormSelect label="Course" name="course_id" v-model="form.course_id" v-bind:options="courseOptions" placeholder="Select course" />
                    <FormInput label="Exam Name" name="exam_name" v-model="form.exam_name" placeholder="Exam name" />
                    <FormSelect label="Exam Type" name="exam_type" v-model="form.exam_type" v-bind:options="typeOptions" placeholder="Select type" />
                    <FormSelect label="Exam Mode" name="exam_mode" v-model="form.exam_mode" v-bind:options="modeOptions" placeholder="Select mode" />
                    <FormInput label="Duration (minutes)" name="duration" type="number" v-model="form.duration" />
                    <FormInput label="Max Marks" name="max_marks" type="number" v-model="form.max_marks" />
                    <FormInput label="Weighted Marks" name="weighted_marks" type="number" v-model="form.weighted_marks" />
                    <FormInput label="Instructions" name="instructions" v-model="form.instructions" placeholder="e.g. Carry ID card" />
                    <FormInput label="Slot Creation Start" name="slot_created_start" type="datetime-local" v-model="form.slot_created_start" />
                    <FormInput label="Slot Creation End" name="slot_created_end" type="datetime-local" v-model="form.slot_created_end" />
                    <FormInput label="Booking Start" name="slot_booking_start" type="datetime-local" v-model="form.slot_booking_start" />
                    <FormInput label="Booking End" name="slot_booking_end" type="datetime-local" v-model="form.slot_booking_end" />
                </div>
                <button type="submit" class="btn">Create Exam</button>
            </form>
        </SectionCard>

        <SectionCard title="All Exams">

            <div class="toolbar">
                <input
                    v-model="searchQuery"
                    v-on:input="fetchExams"
                    type="text"
                    placeholder="Search exams..."
                    class="search-input"
                />
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <RouterLink v-bind:to="`/admin/exams/${row.id}`" class="btn btn-small">
                        Open
                    </RouterLink>
                    <button class="btn btn-small btn-danger" v-on:click="deleteId = row.id">
                        Delete
                    </button>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="deleteId"
            title="Delete Exam"
            message="Are you sure you want to delete this exam?"
            v-on:cancel="deleteId = null"
            v-on:confirm="deleteExam"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { errorMessage } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import FormInput from '@/components/forms/FormInput.vue'
import FormSelect from '@/components/forms/FormSelect.vue'
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue'

const rows = ref([])
const courses = ref([])
const searchQuery = ref('')
const message = ref('')
const isError = ref(false)
const deleteId = ref(null)

const columns = ['ID', 'Exam', 'Course', 'Type', 'Mode', 'Marks', 'Status', 'Actions']
const typeOptions = ['Viva', 'Practical', 'Project Demo', 'Assessment'].map(t => ({ value: t, label: t }))
const modeOptions = [{ value: 'online', label: 'Online' }, { value: 'offline', label: 'Offline' }]

const courseOptions = computed(() => 
courses.value.filter(c => c.status === 'active').map(
    c => ({ value: c.course_id, label: `${c.course_name} (${c.course_code})`}))
)

const emptyForm = {
    course_id: '', exam_name: '', exam_type: '', exam_mode: '',
    duration: '', max_marks: '', weighted_marks: '', instructions: '',
    slot_created_start: '', slot_created_end: '', slot_booking_start: '', slot_booking_end: ''
}

const form = ref({ ...emptyForm })

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchCourses = async () => {
    try {
        const response = await api.get('/admin/courses')
        courses.value = response.data
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const fetchExams = async () => {
    try {
        const response = await api.get('/admin/exams', {
            params: { search: searchQuery.value }
        })
        rows.value = response.data.exam_details.map(e => ({
            id: e.exam_id,
            ID: e.exam_id,
            Exam: e.exam_name,
            Course: e.course_id,
            Type: e.exam_type,
            Mode: e.exam_mode,
            Marks: e.max_marks,
            Status: e.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const createExam = async () => {
    try {
        await api.post('/admin/exams', form.value)
        showMessage('Exam created. Open it to add rubrics.')
        form.value = { ...emptyForm }
        fetchExams()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}
const deleteExam = async () => {
    try {
        await api.delete(`/admin/exams/${deleteId.value}`)
        showMessage('Exam deleted')
        fetchExams()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    deleteId.value = null
}

onMounted(() => {
    fetchCourses()
    fetchExams()
})
</script>