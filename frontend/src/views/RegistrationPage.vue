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

                    <!-- Course ID -->
                    <div class="form-group">
                        <label for="course_id">Course ID</label>
                        <input
                            v-model="course_id"
                            type="text"
                            id="course_id"
                            placeholder="Enter your course ID"
                            required
                        />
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
import axios from 'axios';
import { useRouter } from 'vue-router';
import { ref } from 'vue';

const name = ref('')
const username = ref('')
const email_id = ref('')
const course_id = ref('')
const contact_number = ref('')
const password = ref('')
const confirm_password = ref('')

const router = useRouter()

const handleRegistration  = async () => {
     if (password.value !== confirm_password.value) {
        console.log('Passwords do not match')
        return
    }
    try{
    const response= await axios.post(
        "http://127.0.0.1:5000/register", {
           
            name: name.value,
            username: username.value,
            email_id: email_id.value,
            course_id: course_id.value,
            contact_number: contact_number.value,
            password:password.value
        })
        console.log(response.data.message)
        console.log(response.data.student_id)
        console.log(response.data.user_id)

        router.push('/login')

    } catch (error){
        console.log(error.response?.data|| error.message)
    }   
}

</script>
