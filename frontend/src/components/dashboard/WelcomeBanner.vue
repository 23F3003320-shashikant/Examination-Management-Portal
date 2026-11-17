<template>
    <section class="welcome-banner">

        <div class="welcome-text">

            <h1>{{ title }}</h1>

            <p>
                {{ description }}
            </p>

        </div>

    </section>
</template>

<script setup>
defineProps({
    title: {
        type: String,
        required: true
    },
    description: {
        type: String,
        required: true
    }
})
</script>

<style scoped>
/* Welcome Banner */
.welcome-banner {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, var(--accent, #2563eb), var(--accent-2, #6366f1));
    color: white;
    margin: 30px;
    padding: 36px 32px;
    border-radius: 18px;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.25);
}

/* Do halke gol shapes, design ke liye */
.welcome-banner::before,
.welcome-banner::after {
    content: '';
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.12);
}

.welcome-banner::before {
    width: 240px;
    height: 240px;
    right: -60px;
    top: -80px;
}

.welcome-banner::after {
    width: 160px;
    height: 160px;
    right: 120px;
    bottom: -90px;
    background: rgba(255, 255, 255, 0.08);
}

.welcome-text {
    position: relative;
    z-index: 1;
}

/* Welcome Text */
.welcome-text h1 {
    font-size: 26px;
    margin-bottom: 10px;
}

.welcome-text p {
    font-size: 14px;
    color: #dbeafe;
}
/* Responsive Design */
@media (max-width: 768px) {

    .welcome-banner {
        margin: 16px;
        padding: 20px;
    }

    .welcome-text h1 {
        font-size: 22px;
    }

    .welcome-text p {
        font-size: 13px;
    }

}
</style>