<template>
    <PortalLayout
        title="Manage Examiners"
        description="Create examiner accounts and activate / deactivate them."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Add New Examiner">
            <form v-on:submit.prevent="createExaminer">
                <div class="form-grid">
                    <FormInput label="Name" name="name" v-model="form.name" placeholder="Full name" />
                    <FormInput label="Username" name="username" v-model="form.username" placeholder="Username" />
                    <FormInput label="Email" name="email_id" type="email" v-model="form.email_id" placeholder="Email address" />
                    <FormInput label="Password" name="password" type="password" v-model="form.password" placeholder="Password" />
                    <FormInput label="Department" name="department" v-model="form.department" placeholder="Department" />
                    <FormInput label="Contact Number" name="contact_number" v-model="form.contact_number" placeholder="10 digit number" />
                </div>
                <button type="submit" class="btn">Add Examiner</button>
            </form>
        </SectionCard>

        <SectionCard title="All Examiners">

            <div class="toolbar">
                <input
                    v-model="searchQuery"
                    v-on:input="fetchExaminers"
                    type="text"
                    placeholder="Search examiners..."
                    class="search-input"
                />
            </div>

            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <RouterLink v-bind:to="`/admin/examiners/${row.id}`" class="btn btn-small btn-secondary">
                        Details
                    </RouterLink>
                    <button
                        class="btn btn-small"
                        v-bind:class="{ 'btn-danger': row.Status === 'active' }"
                        v-on:click="toggleStatus(row)"
                    >
                        {{ row.Status === 'active' ? 'Deactivate' : 'Activate' }}
                    </button>
                </template>
            </DataTable>
        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import DataTable from '@/components/common/DataTable.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import FormInput from '@/components/forms/FormInput.vue'

const rows = ref([])
const searchQuery = ref('')
const message = ref('')
const isError = ref(false)

const columns = ['ID', 'Name', 'Email', 'Department', 'Exams', 'Slots', 'Status', 'Actions']

const emptyForm = { name: '', username: '', email_id: '', password: '', department: '', contact_number: '' }
const form = ref({ ...emptyForm })

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchExaminers = async () => {
    try {
        const response = await api.get('/admin/examiners', {
            params: { search: searchQuery.value }
        })
        rows.value = response.data.examiner_details.map(e => ({
            id: e.examiner_id,
            ID: e.examiner_id,
            Name: e.name,
            Email: e.email_id,
            Department: e.department,
            Exams: e.total_exams,
            Slots: e.total_slots,
            Status: e.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const createExaminer = async () => {
    try {
        await api.post('/admin/examiners', form.value)
        showMessage('Examiner created')
        form.value = { ...emptyForm }
        fetchExaminers()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const toggleStatus = async (row) => {
    const newStatus = row.Status === 'active' ? 'inactive' : 'active'
    try {
        await api.put(`/admin/examiners/${row.id}`, { status: newStatus })
        showMessage(`Examiner is now ${newStatus}`)
        fetchExaminers()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchExaminers)
</script>