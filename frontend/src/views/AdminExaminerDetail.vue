<template>
    <PortalLayout
        title="Examiner Details"
        description="Examiner ki details, edit aur uske assigned exams."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard v-bind:title="examiner.name || 'Examiner'">
            <div class="info-list">
                <p><b>Username:</b> {{ examiner.username }}</p>
                <p><b>Email:</b> {{ examiner.email_id }}</p>
                <p><b>Department:</b> {{ examiner.department }}</p>
                <p><b>Contact:</b> {{ examiner.contact_number || '-' }}</p>
                <p><b>Total Slots:</b> {{ examiner.total_slots }}</p>
                <p><b>Status:</b> <StatusBadge v-if="examiner.status" v-bind:status="examiner.status" /></p>
            </div>

            <div class="toolbar" style="margin-top: 16px; margin-bottom: 0;">
                <button class="btn" v-on:click="startEdit">
                    Edit Examiner
                </button>
                <RouterLink to="/admin/examiners" class="btn btn-secondary">
                    Back to Examiners
                </RouterLink>
            </div>
        </SectionCard>

        <!-- Edit form -->
        <SectionCard v-if="editing" title="Edit Examiner">
            <form v-on:submit.prevent="saveExaminer">
                <div class="form-grid">
                    <FormInput label="Name" name="name" v-model="form.name" />
                    <FormInput label="Department" name="department" v-model="form.department" />
                    <FormInput label="Contact Number" name="contact_number" v-model="form.contact_number" placeholder="10 digit number" />
                </div>
                <button type="submit" class="btn">Save Changes</button>
                <button type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="editing = false">
                    Cancel
                </button>
            </form>
        </SectionCard>

        <SectionCard title="Assigned Exams">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <RouterLink v-bind:to="`/admin/exams/${row.id}`" class="btn btn-small btn-secondary">
                        Open
                    </RouterLink>
                    <button class="btn btn-small btn-danger" v-on:click="removeExamId = row.id">
                        Remove
                    </button>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="removeExamId"
            title="Remove from Exam"
            message="Is examiner ko is exam se hatana hai? Agar usne is exam ke slots banaye hain to nahi hata sakte."
            v-on:cancel="removeExamId = null"
            v-on:confirm="removeFromExam"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api, { errorMessage } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import FormInput from '@/components/forms/FormInput.vue'
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue'

const route = useRoute()
const examinerId = route.params.id

const examiner = ref({})
const message = ref('')
const isError = ref(false)
const removeExamId = ref(null)

const editing = ref(false)
const form = ref({ name: '', department: '', contact_number: '' })

const columns = ['Exam ID', 'Exam', 'Status', 'Actions']

const rows = computed(() =>
    (examiner.value.assigned_exams || []).map(e => ({
        id: e.exam_id,
        'Exam ID': e.exam_id,
        Exam: e.exam_name,
        Status: e.exam_status
    }))
)

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchExaminer = async () => {
    try {
        const response = await api.get(`/admin/examiners/${examinerId}`)
        examiner.value = response.data
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const startEdit = () => {
    form.value = {
        name: examiner.value.name,
        department: examiner.value.department,
        contact_number: examiner.value.contact_number || ''
    }
    editing.value = true
}

const saveExaminer = async () => {
    const payload = {
        name: form.value.name,
        department: form.value.department
    }
    // backend khali contact ko galat maanta hai (10 digit chahiye), isliye tabhi bhejo jab likha ho
    if (form.value.contact_number) payload.contact_number = form.value.contact_number

    try {
        await api.put(`/admin/examiners/${examinerId}`, payload)
        showMessage('Examiner updated')
        editing.value = false
        fetchExaminer()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const removeFromExam = async () => {
    try {
        await api.delete(`/admin/exams/${removeExamId.value}/examiners/${examinerId}`)
        showMessage('Examiner removed from exam')
        fetchExaminer()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    removeExamId.value = null
}

onMounted(fetchExaminer)
</script>