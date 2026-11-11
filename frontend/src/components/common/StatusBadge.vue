<template>
    <span class="status-badge">
        {{ status }}
    </span>
</template>

<script setup>
defineProps({
    status:{
        type: String,
        required:true
    }
})
</script>

<style scoped>

/* Status Badge */
.status-badge {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 20px;

    font-size: 12px;
    font-weight: 600;

    background-color: #dbeafe;
    color: #1e40af;
}

</style>