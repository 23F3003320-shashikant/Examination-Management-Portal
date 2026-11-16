<template>
    <PortalLayout
        title="My Slots"
        description="Create slots (only while the exam is in Slot Creation) and manage them."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard v-bind:title="editingId ? 'Edit Slot' : 'Create New Slot'">
            
            <form v-on:submit.prevent="saveSlot">
                <div class="form-grid">
                    <FormSelect
                        v-if="!editingId"
                        label="Exam"
                        name="exam_id"
                        v-model="form.exam_id"
                        v-bind:options="examOptions"
                        placeholder="Select exam"
                    />
                    <p v-else class="muted">Exam: <b>{{ editingExamName }}</b> (exam change nahi ho sakta)</p>
                    <FormSelect
                        label="Exam Center (offline exams)"
                        name="center_id"
                        v-model="form.center_id"
                        v-bind:options="centerOptions"
                        placeholder="Select center"
                    />
                    <FormInput label="Maximum Students" name="maximum_students" type="number" v-model="form.maximum_students" />
                    <FormInput label="Start Time" name="slot_start_time" type="datetime-local" v-model="form.slot_start_time" />
                    <FormInput label="End Time" name="slot_end_time" type="datetime-local" v-model="form.slot_end_time" />
                    <FormInput
                        label="Meeting Link (online exams)"
                        name="meeting_link"
                        v-model="form.meeting_link"
                        v-bind:placeholder="editingId ? 'Khali chhodo to purana link rahega' : 'https://...'"
                    />
                </div>

                <button type="submit" class="btn">
                    {{ editingId ? 'Update Slot' : 'Create Slot' }}
                </button>
                <button v-if="editingId" type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="cancelEdit">
                    Cancel
                </button>
            </form>
        </SectionCard>

        <SectionCard title="All My Slots">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button
                        v-if="canEdit(row)"
                        class="btn btn-small"
                        v-on:click="startEdit(row)"
                    >
                        Edit
                    </button>
                    <button
                        v-if="row.Status !== 'completed'"
                        class="btn btn-small btn-secondary"
                        v-on:click="completeSlot(row.id)"
                    >
                        Complete
                    </button>
                    <button class="btn btn-small btn-danger" v-on:click="deleteId = row.id">
                        Delete
                    </button>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="deleteId"
            title="Delete Slot"
            message="Are you sure you want to delete this slot?"
            v-on:cancel="deleteId = null"
            v-on:confirm="deleteSlot"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { errorMessage, formatDate } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import FormInput from '@/components/forms/FormInput.vue'
import FormSelect from '@/components/forms/FormSelect.vue'
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue'

const rows = ref([])
const exams = ref([])
const message = ref('')
const isError = ref(false)
const deleteId = ref(null)
const editingId = ref(null)
const editingExamName = ref('')

const columns = ['Slot ID', 'Exam', 'Start', 'End', 'Booked', 'Status', 'Actions']

const centers = ref([])
const emptyForm = { exam_id: '', center_id: '', slot_start_time: '', slot_end_time: '', maximum_students: '', meeting_link: '' }

const form = ref({ ...emptyForm })

const examOptions = computed(() =>
    exams.value
        .filter(e => e.status === 'Slot Creation')
        .map(e => ({ value: e.exam_id, label: e.exam_name }))
)
const centerOptions = computed(() =>
    centers.value.map(c => ({ value: c.center_id, label: `${c.center_name} (capacity ${c.capacity})` }))
)

const fetchCenters = async () => {
    try {
        const response = await api.get('/examiner/centers')
        centers.value = response.data.centers
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchExams = async () => {
    try {
        const response = await api.get('/examiner/exams')
        exams.value = response.data.exams
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const fetchSlots = async () => {
    try {
        const response = await api.get('/examiner/slots')
        rows.value = response.data.slots.map(s => ({
            id: s.slot_id,
            examId: s.exam_id,
            rawStart: s.slot_start_time,
            rawEnd: s.slot_end_time,
            maxStudents: s.maximum_students,
            'Slot ID': s.slot_id,
            Exam: s.exam_name,
            Start: formatDate(s.slot_start_time),
            End: formatDate(s.slot_end_time),
            Booked: `${s.booked_count} / ${s.maximum_students}`,
            Status: s.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const canEdit = (row) => {
    const exam = exams.value.find(e => e.exam_id === row.examId)
    return exam?.status === 'Slot Creation' && !['completed', 'cancelled'].includes(row.Status)
}

const startEdit = (row) => {
    editingId.value = row.id
    editingExamName.value = row.Exam
    form.value = {
        exam_id: row.examId,
        slot_start_time: row.rawStart.slice(0, 16),
        slot_end_time: row.rawEnd.slice(0, 16),
        maximum_students: row.maxStudents,
        center_id: '',
        meeting_link: ''
    }
    window.scrollTo({ top: 0, behavior: 'smooth' })
}

const cancelEdit = () => {
    editingId.value = null
    form.value = { ...emptyForm }
}

const saveSlot = async () => {
    try {
        if (editingId.value) {
            const payload = {
                slot_start_time: form.value.slot_start_time,
                slot_end_time: form.value.slot_end_time,
                maximum_students: form.value.maximum_students
            }

            if (form.value.meeting_link) payload.meeting_link = form.value.meeting_link
            if (form.value.center_id) payload.center_id = form.value.center_id

            await api.put(`/examiner/slots/${editingId.value}`, payload)
            showMessage('Slot updated')
            cancelEdit()
        } else {
            await api.post('/examiner/slots', form.value)
            showMessage('Slot created')
            form.value = { ...emptyForm }
        }
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const completeSlot = async (slotId) => {
    try {
        await api.put(`/examiner/slots/${slotId}/complete`)
        showMessage('Slot marked as completed')
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const deleteSlot = async () => {
    try {
        await api.delete(`/examiner/slots/${deleteId.value}`)
        showMessage('Slot deleted')
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    deleteId.value = null
}

onMounted(() => {
    fetchExams()
    fetchSlots()
    fetchCenters()
})
</script>