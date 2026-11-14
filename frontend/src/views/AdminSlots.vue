<template>
    <PortalLayout
        title="Exam Slots"
        description="All slots created by examiners. Reschedule a slot or change its examiner."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Slots">

            <div class="toolbar">
                <select v-model="status" v-on:change="fetchSlots">
                    <option value="">All status</option>
                    <option value="available">available</option>
                    <option value="full">full</option>
                    <option value="completed">completed</option>
                    <option value="cancelled">cancelled</option>
                </select>
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <template v-if="!['completed', 'cancelled'].includes(row.Status)">
                        <button class="btn btn-small" v-on:click="openPanel(row, 'reschedule')">
                            Reschedule
                        </button>
                        <button class="btn btn-small btn-secondary" v-on:click="openPanel(row, 'examiner')">
                            Change Examiner
                        </button>
                    </template>
                    <span v-else class="muted">-</span>
                </template>
            </DataTable>

        </SectionCard>

        <!-- Reschedule form -->
        <SectionCard v-if="panel === 'reschedule'" v-bind:title="`Reschedule Slot #${selected.id} (${selected.Exam})`">
            <form v-on:submit.prevent="rescheduleSlot">
                <div class="form-grid">
                    <FormInput label="New Start Time" name="slot_start_time" type="datetime-local" v-model="rescheduleForm.slot_start_time" />
                    <FormInput label="New End Time" name="slot_end_time" type="datetime-local" v-model="rescheduleForm.slot_end_time" />
                    <FormInput label="Meeting Link (optional)" name="meeting_link" v-model="rescheduleForm.meeting_link" placeholder="Khali chhodo to purana link rahega" />
                </div>
                <button type="submit" class="btn">Save</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="panel = ''">Cancel</button>
            </form>
        </SectionCard>

        <!-- examiner Change form -->
        <SectionCard v-if="panel === 'examiner'" v-bind:title="`Change Examiner of Slot #${selected.id} (${selected.Exam})`">
            <p class="muted" style="margin-bottom: 12px;">
                Abhi ka examiner: {{ selected.Examiner }}. Naya examiner us exam me assigned hona chahiye.
            </p>
            <form v-on:submit.prevent="changeExaminer">
                <FormSelect label="New Examiner" name="examiner_id" v-model="examinerId" v-bind:options="examinerOptions" placeholder="Select examiner" />
                <button type="submit" class="btn">Save</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="panel = ''">Cancel</button>
            </form>
        </SectionCard>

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

const rows = ref([])
const examiners = ref([])
const status = ref('')
const message = ref('')
const isError = ref(false)

const panel = ref('') 
const selected = ref(null)
const rescheduleForm = ref({ slot_start_time: '', slot_end_time: '', meeting_link: '' })
const examinerId = ref('')

const columns = ['Slot ID', 'Exam', 'Examiner', 'Start', 'End', 'Booked', 'Seats Left', 'Status', 'Actions']

const examinerOptions = computed(() =>
    examiners.value.map(e => ({ value: e.examiner_id, label: `${e.name} (${e.department})` }))
)

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchSlots = async () => {
    try {
        const response = await api.get('/admin/slots', { params: { status: status.value } })
        rows.value = response.data.slots.map(s => ({
            id: s.slot_id,
            rawStart: s.slot_start_time,
            rawEnd: s.slot_end_time,
            'Slot ID': s.slot_id,
            Exam: s.exam_name,
            Examiner: s.examiner_name,
            Start: formatDate(s.slot_start_time),
            End: formatDate(s.slot_end_time),
            Booked: `${s.booked_count} / ${s.maximum_students}`,
            'Seats Left': s.available_seats,
            Status: s.status
        }))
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

const openPanel = (row, type) => {
    selected.value = row
    panel.value = type
    examinerId.value = ''
    rescheduleForm.value = {
        slot_start_time: row.rawStart.slice(0, 16),
        slot_end_time: row.rawEnd.slice(0, 16),
        meeting_link: ''
    }
}

const rescheduleSlot = async () => {
    const payload = {
        slot_start_time: rescheduleForm.value.slot_start_time,
        slot_end_time: rescheduleForm.value.slot_end_time
    }
    if (rescheduleForm.value.meeting_link) payload.meeting_link = rescheduleForm.value.meeting_link

    try {
        await api.put(`/admin/slots/${selected.value.id}/reschedule`, payload)
        showMessage('Slot rescheduled')
        panel.value = ''
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const changeExaminer = async () => {
    try {
        await api.put(`/admin/slots/${selected.value.id}/examiner`, { examiner_id: examinerId.value })
        showMessage('Examiner changed')
        panel.value = ''
        fetchSlots()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(() => {
    fetchSlots()
    fetchExaminers()
})
</script>