
<template>
    <header class="topbar">

        <!-- Welcome Message -->
        <div class="topbar-welcome">
            <h2>Welcome back!</h2>
            <p>Here is your dashboard overview.</p>
        </div>

        <!-- User Information -->
        <div class="topbar-user">

            <div class="user-info">
                <h3>{{ userName }}</h3>
                <p>{{ userId }}</p>
            </div>

            <!-- Logout Button -->
            <button
                class="logout-btn"
                v-on:click="handleLogout"
            >
                Logout
            </button>

        </div>

    </header>
</template>

<script setup>
import { useRouter } from 'vue-router'

defineProps({
    userName: {
        type: String,
        required: true
    },
    userId: {
        type: String,
        required: true
    }
})

const router = useRouter()

const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')

    router.push('/login')
}
</script>

<style scoped>
/* Main Topbar */
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;

    background-color: white;
    padding: 18px 30px;
    border-bottom: 1px solid #e2e8f0;
}

/* Welcome Message */
.topbar-welcome h2 {
    font-size: 20px;
    color: #1e293b;
    margin-bottom: 5px;
}

.topbar-welcome p {
    font-size: 13px;
    color: #64748b;
}

/* User Information */
.topbar-user {
    display: flex;
    align-items: center;
    gap: 20px;
}

.user-info h3 {
    font-size: 14px;
    color: #1e293b;
}

.user-info p {
    font-size: 12px;
    color: #64748b;
}

/* Logout Button */
.logout-btn {
    background-color: #2563eb;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    cursor: pointer;
    transition: 0.3s;
}

.logout-btn:hover {
    background-color: #1e40af;
}

/* Responsive Design */
@media (max-width: 600px) {
    .topbar {
        flex-wrap: wrap;
        padding: 16px;
    }

    .topbar-user {
        width: 100%;
        justify-content: space-between;
    }
}
</style>
