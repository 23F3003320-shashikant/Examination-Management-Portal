<template>
    <div class="form-group">
        <label v-bind:for="name">
        {{ label }}
        </label>

        <textarea v-bind:id="name"
                v-bind:placeholder="placeholder"
                v-bind:rows="rows" ></textarea>
    </div>

</template>

<script setup>
defineProps({
    label: {
        type: String,
        required: true
    },
    name: {
        type: String,
        required: true
    },
    placeholder: {
        type: String,
        default: ''
    },
    rows: {
        type: Number,
        default: 4
    }
})
</script>

<style scoped>
.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 16px;
}

.form-group label {
    font-size: 14px;
    font-weight: 600;
    color: #334155;
}

.form-group textarea {
    width: 100%;
    padding: 12px 14px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 14px;
    color: #334155;
    outline: none;
    resize: vertical;
}

.form-group textarea:focus {
    border-color: #2563eb;
}
</style>