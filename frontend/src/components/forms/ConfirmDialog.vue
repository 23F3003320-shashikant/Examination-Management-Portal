<template>
    <div class="dialog-overlay">

        <div class="dialog-box">

            <h2>{{ title }}</h2>

            <p>{{ message }}</p>

            <div class="dialog-actions">

                <button v-on:click="emit('cancel')">
                    Cancel
                </button>

                <button v-on:click="emit('confirm')">
                    Confirm
                </button>

            </div>

        </div>

    </div>
</template>

<script setup>
defineProps({
    title: {
        type: String,
        required: true
    },
    message: {
        type: String,
        required: true
    }
})

const emit = defineEmits(['cancel', 'confirm'])

</script>

<style scoped>
.dialog-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(15, 23, 42, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.dialog-box {
    width: 400px;
    max-width: 90%;
    background-color: white;
    padding: 24px;
    border-radius: 12px;
    box-shadow: 0 4px 15px rgba(15, 23, 42, 0.15);
}

.dialog-box h2 {
    font-size: 20px;
    color: #1e293b;
    margin-bottom: 12px;
}

.dialog-box p {
    font-size: 14px;
    color: #64748b;
    margin-bottom: 24px;
}

.dialog-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
}

.dialog-actions button {
    padding: 10px 18px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
}

.dialog-actions button:first-child {
    background-color: #e2e8f0;
    color: #334155;
}

.dialog-actions button:last-child {
    background-color: #2563eb;
    color: white;
}
</style>