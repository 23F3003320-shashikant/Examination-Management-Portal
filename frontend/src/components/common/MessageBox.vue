<template>
    <p
        v-if="text"
        class="message-box"
        v-bind:class="{ 'message-error': error }"
    >
        {{ text }}
    </p>
</template>

<script setup>
defineProps({
    text: {
        type: String,
        default: ''
    },
    error: {
        type: Boolean,
        default: false
    }
})
</script>

<style scoped>
.message-box {
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 14px;
    background-color: #dcfce7;
    color: #166534;
}

.message-error {
    background-color: #fee2e2;
    color: #991b1b;
}
</style>