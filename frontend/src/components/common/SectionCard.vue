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
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.6);
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
}

.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 18px;
    padding-bottom: 12px;
    border-bottom: 1px solid #e2e8f0;
}

/* Title ke saamne chhoti rangeen patti */
.section-header::before {
    content: '';
    width: 4px;
    height: 20px;
    border-radius: 4px;
    background: linear-gradient(180deg, var(--accent, #2563eb), var(--accent-2, #6366f1));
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

.section-card:hover {
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.1);
}
</style>