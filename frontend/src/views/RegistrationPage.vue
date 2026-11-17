<template>
    <div class="page-container">

        <div class="auth-card">

            <!-- LEFT SECTION -->
            <div class="auth-left">
                <h1>Join EMP Today!</h1>
                <p>
                    Register now to access exams,
                    track your progress and more.
                </p>
            </div>

            <!-- RIGHT SECTION -->
            <div class="auth-right">

                <h1>Create Your Account</h1>
                <p>Fill in the details below to register</p>

                <form @submit.prevent="handleRegistration">

                    <!-- Full Name -->
                    <div class="form-group">
                        <label for="name">Full Name</label>
                        <input
                            v-model="name"
                            type="text"
                            id="name"
                            placeholder="Enter your full name"
                            required
                        />
                    </div>

                    <!-- Username -->
                    <div class="form-group">
                        <label for="username">Username</label>
                        <input
                            v-model="username"
                            type="text"
                            id="username"
                            placeholder="Choose a username"
                            required
                        />
                    </div>

                    <!-- Email Address -->
                    <div class="form-group">
                        <label for="email_id">Email Address</label>
                        <input
                            v-model="email_id"
                            type="email"
                            id="email_id"
                            placeholder="Enter your email address"
                            required
                        />
                    </div>

                    <!-- Course -->
                    <div class="form-group">
                        <label for="course_id">Course</label>
                        <select v-model="course_id" id="course_id" required>
                            <option value="" disabled>Select your course</option>
                            <option
                                v-for="course in courses"
                                v-bind:key="course.course_id"
                                v-bind:value="course.course_id"
                            >
                                {{ course.course_name }} ({{ course.course_code }})
                            </option>
                        </select>
                    </div>

                    <!-- Contact Number -->
                    <div class="form-group">
                        <label for="contact_number">Contact Number</label>
                        <input
                            v-model="contact_number"
                            type="tel"
                            id="contact_number"
                            maxlength="10"
                            placeholder="Enter your contact number"
                            required
                        />
                    </div>

                    <!-- Password -->
                    <div class="form-group">
                        <label for="password">Password</label>
                        <input
                            v-model="password"
                            type="password"
                            id="password"
                            placeholder="Enter your password"
                            required
                        />
                    </div>

                    <!-- Confirm Password -->
                    <div class="form-group">
                        <label for="confirm-password">Confirm Password</label>
                        <input
                            v-model="confirm_password"
                            type="password"
                            id="confirm-password"
                            placeholder="Confirm your password"
                            required
                        />
                    </div>

                    <!-- Error Message -->
                    <p v-if="error" class="form-error">{{ error }}</p>

                    <!-- Register Button -->
                    <button type="submit" class="primary-btn">
                        Register
                    </button>

                </form>

                <!-- Login Navigation -->
                <p>
                    Already have an account?
                    <RouterLink to="/login">Login here</RouterLink>
                </p>

            </div>
        </div>
    </div>
</template>

<script setup>
import api, { errorMessage } from '../api';
import { useRouter } from 'vue-router';
import { ref, onMounted } from 'vue';


const name = ref('')
const username = ref('')
const email_id = ref('')
const course_id = ref('')
const courses = ref([])
const contact_number = ref('')
const password = ref('')
const confirm_password = ref('')
const error = ref('')

const router = useRouter()

onMounted( async () => {
    try{
        const response = await  api.get('/courses')
        courses.value = response.data.courses
    } catch(err) {
        error.value = errorMessage(err)
    }
})

const handleRegistration = async () => {
    if ( password.value !== confirm_password.value) {
        error.value = 'Passwords do not match'
        return 
    }
    try{
        error.value = ''
        await api.post('/register', {
            name: name.value,
            username: username.value,
            email_id: email_id.value,
            course_id:course_id.value,
            contact_number:contact_number.value,
            password: password.value
        })
        router.push('/login')
    } catch(err){
        error.value = errorMessage(err)
    }
}
</script>
