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
    background: linear-gradient(135deg, #2563eb, #1e40af);
    color: white;

    margin: 30px;
    padding: 30px;
    border-radius: 12px;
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