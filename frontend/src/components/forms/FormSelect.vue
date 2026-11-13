<template>
    <div class="form-group">

        <label v-bind:for="name">
            {{ label }}
        </label>

        <select
            v-bind:id="name"
            v-bind:value="modelValue"
            v-on:change="emit('update:modelValue', $event.target.value)"
        >

            <option value="" disabled>
                {{ placeholder }}
            </option>

            <option
                v-for="option in options"
                v-bind:key="option.value"
                v-bind:value="option.value"
            >
                {{ option.label }}
            </option>

        </select>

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
        default: 'Select an option'
    },
    options: {
        type: Array,
        required: true
    },
    // v-model ke liye
    modelValue: {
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

/* Dropdown Label */
.form-group label {
    font-size: 14px;
    font-weight: 600;
    color: #334155;
}

/* Select Dropdown */
.form-group select {
    width: 100%;
    padding: 12px 14px;

    border: 1px solid #cbd5e1;
    border-radius: 8px;

    font-size: 14px;
    color: #334155;

    background-color: white;
    outline: none;
}

/* Dropdown Focus */
.form-group select:focus {
    border-color: #2563eb;
}

</style>