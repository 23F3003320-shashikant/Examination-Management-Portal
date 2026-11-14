<template>
    <PortalLayout
        title="My Results"
        description="Results are visible only after the admin publishes them."
    >

        <MessageBox v-bind:text="message" v-bind:error="true" />

        <SectionCard title="Published Results">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button class="btn btn-small" v-on:click="viewDetail(row.id)">
                        View Details
                    </button>
                </template>
            </DataTable>
        </SectionCard>

        <SectionCard v-if="detail" v-bind:title="`${detail.exam_name} - Marks`">
            <p class="muted" style="margin-bottom: 12px;">
                Examiner: {{ detail.examiner_name }} &nbsp;|&nbsp;
                Total: {{ detail.total_marks }} / {{ detail.max_marks }}
                <span v-if="detail.remarks"> &nbsp;|&nbsp; Remarks: {{ detail.remarks }}</span>
            </p>

            <DataTable v-bind:columns="detailColumns" v-bind:rows="detailRows" />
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

const rows = ref([])
const detail = ref(null)
const message = ref('')

const columns = ['Exam', 'Marks', 'Evaluated On', 'Actions']
const detailColumns = ['Criterion', 'Marks', 'Remarks']

const detailRows = computed(() =>
    (detail.value?.marks || []).map(m => ({
        Criterion: m.criterion_name,
        Marks: `${m.marks_obtained} / ${m.maximum_marks}`,
        Remarks: m.remarks || '-'
    }))
)

onMounted(async () => {
    try {
        const response = await api.get('/student/results')
        rows.value = response.data.results.map(r => ({
            id: r.booking_id,
            Exam: r.exam_name,
            Marks: `${r.total_marks} / ${r.max_marks}`,
            'Evaluated On': formatDate(r.evaluation_date)
        }))
    } catch (error) {
        message.value = errorMessage(error)
    }
})

const viewDetail = async (bookingId) => {
    try {
        const response = await api.get(`/student/results/${bookingId}`)
        detail.value = response.data
    } catch (error) {
        message.value = errorMessage(error)
    }
}
</script>