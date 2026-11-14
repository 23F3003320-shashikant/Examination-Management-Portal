<template>
    <PortalLayout
        title="Examiner Details"
        description="Examiner ki details aur uske assigned exams."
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
                <RouterLink to="/admin/examiners" class="btn btn-secondary">
                    Back to Examiners
                </RouterLink>
            </div>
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
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue'

const route = useRoute()
const examinerId = route.params.id

const examiner = ref({})
const message = ref('')
const isError = ref(false)
const removeExamId = ref(null)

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