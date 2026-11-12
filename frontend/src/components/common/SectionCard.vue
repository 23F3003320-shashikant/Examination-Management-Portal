<template>
    <section class="section-card">

        <div class="section-header">
            <h2>{{ title }}</h2>
        </div>

        <div class="section-content">
            <slot></slot>
        </div>

    </section>
</template>

<script setup>
defineProps({
    title:{
        type: String,
        required: true
    }
})
</script>

<style scoped>

/* Main Section Card */
.section-card {
    background-color: white;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
}

/* Section Header */
.section-header {
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 1px solid #e2e8f0;
}

/* Section Title */
.section-header h2 {
    font-size: 18px;
    color: #1e293b;
}

/* Section Content */
.section-content {
    width: 100%;
}
/* Responsive Design */
@media (max-width: 768px) {
    .section-card {
        padding: 16px;
    }

    .section-header {
        margin-bottom: 14px;
    }
}
</style>