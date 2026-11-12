<template>
    <SectionCard
        title="Recent Activities"
        class="recent-activities"
    >

        <DataTable
            v-bind:columns="columns"
            v-bind:rows="rows"
        />

    </SectionCard>
</template>

<script setup>
import SectionCard from '../common/SectionCard.vue'
import DataTable from '../common/DataTable.vue'

defineProps({
    columns: {
        type: Array,
        required: true
    },
    rows: {
        type: Array,
        required: true
    }
})
</script>

<style scoped>
.recent-activities {
    width: 100%;
    margin-top: 25px;
}
</style>
