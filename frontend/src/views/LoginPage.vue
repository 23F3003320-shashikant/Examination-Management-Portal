
<template>
    <div class="page-container">

        <div class="auth-card">

            <!-- LEFT SECTION -->
            <div class="auth-left">
                <h1>Welcome Back!</h1>
                <p>
                    Login to access your examinations,
                    manage your bookings and track your progress.
                </p>
            </div>

            <!-- RIGHT SECTION -->
            <div class="auth-right">

                <h1>Examination Management Portal</h1>
                <p>Welcome back! Please login to your account.</p>

                <form @submit.prevent="handleLogin">

                    <!-- Email Address -->
                    <div class="form-group">
                        <label for="email">Email Address</label>
                        <input
                            v-model="email_id"
                            type="email"
                            id="email"
                            placeholder="Enter your email address"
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

                    <!-- Login Button -->
                    <button type="submit" class="primary-btn">
                        Login
                    </button>

                </form>

                <!-- Registration Navigation -->
                <p>
                    Don't have an account?
                    <RouterLink to="/register">Register here</RouterLink>
                </p>

            </div>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const email_id = ref('')
const password = ref('')

const router = useRouter()

const handleLogin = async () => {
    try {
        const response = await axios.post(
            'http://127.0.0.1:5000/login',
            {
                email_id: email_id.value,
                password: password.value
            }
        )

        console.log(response.data.message)

        localStorage.setItem('token', response.data.token)
        localStorage.setItem('role', response.data.role)

        if (response.data.role === 'admin') {
            router.push('/admin/dashboard')
        }
        else if (response.data.role === 'examiner') {
            router.push('/examiner/dashboard')
        }
        else if (response.data.role === 'student') {
            router.push('/student/dashboard')
        }
        else {
            console.log('Invalid user role')
        }

    } catch (error) {
        console.log(error.response?.data || error.message)
    }
}

</script>
