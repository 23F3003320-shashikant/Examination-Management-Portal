<template>
    <PortalLayout
        title="My Profile"
        v-bind:description="isAdmin ? 'Apna password badlo.' : 'Update your name, contact number or password.'"
    >

        <MessageBox v-bind:text="message" v-bind:error="isError" />

        <SectionCard title="Account">
            <div class="info-list">
                <p><b>Username:</b> {{ profile.username }}</p>
                <p><b>Email:</b> {{ profile.email_id }}</p>
                <p v-if="profile.course_name"><b>Course:</b> {{ profile.course_name }}</p>
                <p v-if="profile.department"><b>Department:</b> {{ profile.department }}</p>
            </div>
        </SectionCard>

        <SectionCard v-bind:title="isAdmin ? 'Change Password' : 'Edit Profile'">
            <form v-on:submit.prevent="saveProfile">
                <div class="form-grid">
                    <template v-if="!isAdmin">
                        <FormInput label="Name" name="name" v-model="form.name" />
                        <FormInput label="Contact Number" name="contact_number" v-model="form.contact_number" placeholder="10 digit number" />
                    </template>
                    <FormInput
                        v-bind:label="isAdmin ? 'New Password' : 'New Password (optional)'"
                        name="password"
                        type="password"
                        v-model="form.password"
                        placeholder="Leave empty to keep old password"
                    />
                </div>
                <button type="submit" class="btn">Save Changes</button>
            </form>
        </SectionCard>

    </PortalLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMessage } from '@/api'
import PortalLayout from '@/layouts/PortalLayout.vue'
import SectionCard from '@/components/common/SectionCard.vue'
import MessageBox from '@/components/common/MessageBox.vue'
import FormInput from '@/components/forms/FormInput.vue'

const isAdmin = localStorage.getItem('role') === 'admin'

const profile = ref({})
const form = ref({ name: '', contact_number: '', password: '' })
const message = ref('')
const isError = ref(false)

const showMessage = (text, error = false) => {
    message.value = text
    isError.value = error
}

const fetchProfile = async () => {
    try {
        const response = await api.get('/me')
        profile.value = response.data
        form.value = {
            name: response.data.name || '',
            contact_number: response.data.contact || '',
            password: ''
        }
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

const saveProfile = async () => {
    const payload = isAdmin ? { password: form.value.password } : form.value

    if (isAdmin && !form.value.password) {
        showMessage('Naya password likho', true)
        return
    }

    try {
        await api.put('/profile', payload)
        showMessage('Profile updated')
        fetchProfile()
    } catch (error) {
        showMessage(errorMessage(error), true)
    }
}

onMounted(fetchProfile)
</script>