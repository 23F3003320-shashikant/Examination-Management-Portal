<template>
   <span
        class="status-badge"
        v-bind:class="{
            'status-confirmed': tone === 'green',
            'status-pending': tone === 'yellow',
            'status-upcoming': tone === 'blue',
            'status-inactive': tone === 'red'
        }"
    >
        {{ status }}
    </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
    status:{
        type: String,
        required:true
    }
})

const tone = computed(() => {
    const green = ['Confirmed', 'active', 'available', 'booked', 'completed', 'published', 'Booking Open', 'Completed']
    const yellow = ['Pending', 'full', 'Draft', 'Slot Creation']
    const blue = ['Upcoming', 'Closed']
    const red = ['inactive', 'cancelled']

    if (green.includes(props.status)) return 'green'
    if (yellow.includes(props.status)) return 'yellow'
    if (blue.includes(props.status)) return 'blue'
    if (red.includes(props.status)) return 'red'
    return ''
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
    background-color: #e2e8f0;
    color: #334155;
}

/* Green */
.status-confirmed {
    background-color: #dcfce7;
    color: #166534;
}

/* Yellow */
.status-pending {
    background-color: #fef3c7;
    color: #92400e;
}

/* Blue */
.status-upcoming {
    background-color: #dbeafe;
    color: #1e40af;
}

/* Red */
.status-inactive {
    background-color: #fee2e2;
    color: #991b1b;
}
</style>