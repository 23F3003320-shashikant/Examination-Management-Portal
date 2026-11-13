<template>
    <div class="form-group">

        <label v-bind:for="name">
            {{ label }}
        </label>

        <input
            v-bind:type="type"
            v-bind:id="name"
            v-bind:placeholder="placeholder"
            v-bind:value="modelValue"
            v-on:input="emit('update:modelValue', $event.target.value)"
        />

    </div>
</template>

<script setup>
defineProps({
    label:{
        type: String,
        required: true
    },
    name:{
        type: String,
        required: true
    },
    type:{
        type: String,
        default: 'text'
    },
    placeholder:{
        type: String,
        default: ''
    },
    // v-model ke liye
    modelValue:{
        type: [String, Number],
        default: ''
    }
})

const emit = defineEmits(['update:modelValue'])
</script>

<style scoped>

/* Form Group */
.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 16px;
}

/* Input Label */
.form-group label {
    font-size: 14px;
    font-weight: 600;
    color: #334155;
}

/* Input Field */
.form-group input {
    width: 100%;
    padding: 12px 14px;

    border: 1px solid #cbd5e1;
    border-radius: 8px;

    font-size: 14px;
    color: #334155;

    outline: none;
}

/* Input Focus */
.form-group input:focus {
    border-color: #2563eb;
}

</style>