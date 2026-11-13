<template>
    <PortalLayout
        title="Manage Courses"
        description="Create, activate / deactivate and delete courses."
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Add New Course">
            <form v-on:submit.prevent="createCourse">
                <div class="form-grid">
                    <FormInput label="Course Code" name="course_code" v-model="form.course_code" placeholder="e.g. BCA" />
                    <FormInput label="Course Name" name="course_name" v-model="form.course_name" placeholder="Course name" />
                    <FormInput label="Department" name="course_department" v-model="form.course_department" placeholder="Department" />
                    <FormInput label="Description" name="description" v-model="form.description" placeholder="Optional" />
                </div>
                <button type="submit" class="btn">Add Course</button>
            </form>
        </SectionCard>

        <SectionCard title="All Courses">
            <DataTable v-bind:columns="columns" v-bind:rows="rows">
                <template v-slot:actions="{ row }">
                    <button class="btn btn-small btn-secondary" v-on:click="toggleStatus(row)">
                        {{ row.Status === 'active' ? 'Deactivate' : 'Activate' }}
                    </button>
                    <button class="btn btn-small btn-danger" v-on:click="deleteId = row.id">
                        Delete
                    </button>
                </template>
            </DataTable>
        </SectionCard>

        <ConfirmDialog
            v-if="deleteId"
            title="Delete Course"
            message="Are you sure? If the course has students or exams, it will only be set to inactive."
            v-on:cancel="deleteId = null"
            v-on:confirm="deleteCourse"
        />

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage } from '@/api';
import PortalLayout from '@/layouts/PortalLayout.vue';
import SectionCard from '@/components/common/SectionCard.vue';
import DataTable from '@/components/common/DataTable.vue';
import MessageBox from '@/components/common/MessageBox.vue';
import FormInput from '@/components/forms/FormInput.vue';
import ConfirmDialog from '@/components/forms/ConfirmDialog.vue';

const rows = ref([])
const message = ref('')
const isError = ref(false)
const deleteId = ref(null)

const columns = ['Code', 'Name', 'Department', 'Status', 'Actions']

const emptyForm = { course_code: '', course_name: '', course_department: '', description: ''}
const form = ref({ ...emptyForm })

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchCourses = async () => {
    try {
        const response = await api.get('/admin/courses')
        rows.value = response.data.map(c => ({
             id: c.course_id,
            Code: c.course_code,
            Name: c.course_name,
            Department: c.course_department,
            Status: c.status
        }))
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const createCourse = async () => {
    try {
        await api.post('/admin/courses', form.value)
        showMessage('Course created')
        form.value = { ...emptyForm }
        fetchCourses()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const toggleStatus = async (row) => {
    const newStatus = row.Status === 'active' ? 'inactive' : 'active'
    try {
        await api.put(`/admin/courses/${row.id}`, { status: newStatus})
        showMessage(`Course is now ${newStatus}`)
        fetchCourses()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}
 const deleteCourse = async () => {
    try {
        const response = await api.delete('/admin/courses/${deleteId.value}')
        showMessage(response.data.message)
        fetchCourses()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
    deleteId.value = null
 }

 onMounted(fetchCourses)

</script>