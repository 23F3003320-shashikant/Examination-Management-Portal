<template>
    <section class="summary-cards">

        <div class="summary-card" v-for="card in cards" :key="card.title">

            <h3>{{ card.title }}</h3>

            <h2>{{ card.value }}</h2>

            <p>{{ card.description }}</p>

        </div>

    </section>
</template>

<script setup>
defineProps({
    cards: {
        type: Array,
        required: true
    }
})
</script>

<style scoped>

/* Cards Container */
.summary-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
}

/* Individual Card */
.summary-card {
    background-color: white;
    padding: 22px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
}

/* Card Title */
.summary-card h3 {
    font-size: 14px;
    color: #64748b;
    margin-bottom: 12px;
}

/* Card Value */
.summary-card h2 {
    font-size: 28px;
    color: #1e293b;
    margin-bottom: 8px;
}

/* Card Description */
.summary-card p {
    font-size: 13px;
    color: #64748b;
}

@media (max-width: 768px) {
    .summary-cards {
        grid-template-columns: repeat(2, 1fr);
    }
}
</style>