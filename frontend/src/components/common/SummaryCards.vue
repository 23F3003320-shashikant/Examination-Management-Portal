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
    transition: transform 0.25s, box-shadow 0.25s;
}

/* Individual Card */
.summary-card {
    position: relative;
    overflow: hidden;
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.6);
    padding: 22px 22px 22px 26px;
    border-radius: 16px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
    transition: transform 0.25s, box-shadow 0.25s;
}

/* Left side ki rangeen patti */
.summary-card::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 5px;
    background: linear-gradient(180deg, var(--accent, #2563eb), var(--accent-2, #6366f1));
}

.summary-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 32px rgba(15, 23, 42, 0.18);
}

.summary-card h3 {
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #64748b;
    margin-bottom: 12px;
}

.summary-card h2 {
    font-size: 34px;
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

.summary-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.12);
}
</style>