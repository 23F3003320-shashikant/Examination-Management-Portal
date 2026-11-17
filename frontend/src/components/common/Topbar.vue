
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
    position: sticky;
    top: 0;
    z-index: 10;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;

    background-color: rgba(255, 255, 255, 0.8);
    backdrop-filter: blur(12px);
    padding: 18px 30px;
    border-bottom: 1px solid rgba(226, 232, 240, 0.8);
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
    background: linear-gradient(135deg, var(--accent, #2563eb), var(--accent-2, #6366f1));
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
}

.logout-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(79, 70, 229, 0.35);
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
