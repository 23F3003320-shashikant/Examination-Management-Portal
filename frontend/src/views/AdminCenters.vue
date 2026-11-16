<template>
    <PortalLayout
        title="Manage Exam Centers"
        description="Add, edit, activate / deactivate and delete exam centers."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard v-bind:title="editingId ? 'Edit Center' : 'Add New Center'">
            <form v-on:submit.prevent="saveCenter">
                <div class="form-grid">
                    <FormInput label="Center Name" name="center_name" v-model="form.center_name" placeholder="e.g. Main Campus Exam Hall" />
                    <FormInput label="Address" name="address" v-model="form.address" placeholder="Full address" />
                    <FormInput label="Capacity" name="capacity" type="number" v-model="form.capacity" placeholder="Max students" />
                </div>

                <button type="submit" class="btn">
                    {{ editingId ? 'Update Center' : 'Add Center' }}
                </button>
                <button v-if="editingId" type="button" class="btn btn-secondary" style="margin-left: 10px;" v-on:click="cancelEdit">
                    Cancel
                </button>
            </form>
        </SectionCard>

        <SectionCard title="All Centers">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button class="btn btn-small" v-on:click="startEdit(row)">Edit</button>
                    <button class="btn btn-small btn-secondary" v-on:click="toggleStatus(row)">
                        {{ row.Status === 'active' ? 'Deactivate' : 'Activate' }}
                    </button>
                    <button class="btn btn-small btn-danger" v-on:click="deleteId = row.id">Delete</button>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="deleteId"
            title="Delete Center"
            message="Are you sure? If the center is used in any slot, it will only be set to inactive."
            v-on:cancel="deleteId = null"
            v-on:confirm="deleteCenter"
        />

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
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue'

const rows = ref([])
const message = ref('')
const isError = ref(false)
const deleteId = ref(null)
const editingId = ref(null)

const columns = ['Name', 'Address', 'Capacity', 'Slots', 'Status', 'Actions']

const emptyForm = { center_name: '', address: '', capacity: '' }
const form = ref({ ...emptyForm })

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchCenters = async () => {
    try {
        const response = await api.get('/admin/centers')
        rows.value = response.data.centers.map(c => ({
            id: c.center_id,
            Name: c.center_name,
            Address: c.address,
            Capacity: c.capacity,
            Slots: c.total_slots,
            Status: c.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const startEdit = (row) => {
    editingId.value = row.id
    form.value = { center_name: row.Name, address: row.Address, capacity: row.Capacity }
    window.scrollTo({ top: 0, behavior: 'smooth' })
}

const cancelEdit = () => {
    editingId.value = null
    form.value = { ...emptyForm }
}

const saveCenter = async () => {
    try {
        if (editingId.value) {
            await api.put(`/admin/centers/${editingId.value}`, form.value)
            showMessage('Center updated')
        } else {
            await api.post('/admin/centers', form.value)
            showMessage('Center created')
        }
        cancelEdit()
        fetchCenters()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const toggleStatus = async (row) => {
    const newStatus = row.Status === 'active' ? 'inactive' : 'active'
    try {
        await api.put(`/admin/centers/${row.id}`, { status: newStatus })
        showMessage(`Center is now ${newStatus}`)
        fetchCenters()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const deleteCenter = async () => {
    try {
        const response = await api.delete(`/admin/centers/${deleteId.value}`)
        showMessage(response.data.message)
        fetchCenters()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    deleteId.value = null
}

onMounted(fetchCenters)
</script>