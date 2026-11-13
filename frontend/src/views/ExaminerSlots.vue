<template>
    <PortalLayout
        title="My Slots"
        description="Create slots (only while the exam is in Slot Creation) and manage them."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Create New Slot">
            <form v-on:submit.prevent="createSlot">
                <div class="form-grid">
                    <FormSelect label="Exam" name="exam_id" v-model="form.exam_id" v-bind:options="examOptions" placeholder="Select exam" />
                    <FormInput label="Maximum Students" name="maximum_students" type="number" v-model="form.maximum_students" />
                    <FormInput label="Start Time" name="slot_start_time" type="datetime-local" v-model="form.slot_start_time" />
                    <FormInput label="End Time" name="slot_end_time" type="datetime-local" v-model="form.slot_end_time" />
                    <FormInput label="Meeting Link (online exams)" name="meeting_link" v-model="form.meeting_link" placeholder="https://..." />
                </div>
                <button type="submit" class="btn">Create Slot</button>
            </form>
        </SectionCard>

        <SectionCard title="All My Slots">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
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
import api, { errorMessage, formatDate } from '../api'
import PortalLayout from '../layouts/PortalLayout.vue'
import SectionCard from '../components/common/SectionCard.vue'
import DataTable from '../components/common/DataTable.vue'
import MessageBox from '../components/common/MessageBox.vue'
import FormInput from '../components/forms/FormInput.vue'
import FormSelect from '../components/forms/FormSelect.vue'
import ConfirmDialog from '../components/forms/ConfirmDialog.vue'

const rows = ref([])
const exams = ref([])
const message = ref('')
const isError = ref(false)
const deleteId = ref(null)

const columns = ['Slot ID', 'Exam', 'Start', 'End', 'Booked', 'Status', 'Actions']

const emptyForm = { exam_id: '', slot_start_time: '', slot_end_time: '', maximum_students: '', meeting_link: '' }
const form = ref({ ...emptyForm })

const examOptions = computed(() =>
    exams.value
        .filter(e => e.status === 'Slot Creation')
        .map(e => ({ value: e.exam_id, label: e.exam_name }))
)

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

const createSlot = async () => {
    try {
        await api.post('/examiner/slots', form.value)
        showMessage('Slot created')
        form.value = { ...emptyForm }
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
})
</script>