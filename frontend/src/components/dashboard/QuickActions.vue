<template>
    <SectionCard
        title="Quick Actions"
        class="quick-actions-section"
    >

        <div class="quick-actions">

            <RouterLink
                v-for="action in actions"
                v-bind:key="action.name"
                v-bind:to="action.path"
                class="action-link"
            >

                <h3>{{ action.name }}</h3>

                <p>{{ action.description }}</p>

            </RouterLink>

        </div>

    </SectionCard>
</template>
<script setup>
import SectionCard from '../common/SectionCard.vue'

defineProps({
    actions: {
        type: Array,
        required: true
    }
})
</script>

<style scoped>
.quick-actions-section {
    width: 100%;
    margin-top: 25px;
}

.quick-actions {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
}

.action-link {
    display: block;
    padding: 20px;
    background-color: #f0f5ff;
    border-radius: 10px;
    text-decoration: none;
    color: #1e293b;
    transition: 0.3s;
}

.action-link:hover {
    background-color: #dbeafe;
    transform: translateY(-3px);
}

.action-link h3 {
    font-size: 16px;
    margin-bottom: 8px;
}

.action-link p {
    font-size: 13px;
    color: #64748b;
}

@media (max-width: 600px) {
    .quick-actions {
        grid-template-columns: 1fr;
    }
}
</style>