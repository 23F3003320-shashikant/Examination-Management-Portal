<template>
   <span
        class="status-badge"
        v-bind:class="{
            'status-confirmed': status === 'Confirmed',
            'status-pending': status === 'Pending',
            'status-upcoming': status === 'Upcoming',
            'status-active': status === 'active',
            'status-inactive': status === 'inactive'
        }"
    >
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
}

/* Confirmed - Green */
.status-confirmed {
    background-color: #dcfce7;
    color: #166534;
}

/* Pending - Yellow */
.status-pending {
    background-color: #fef3c7;
    color: #92400e;
}

/* Upcoming - Blue */
.status-upcoming {
    background-color: #dbeafe;
    color: #1e40af;
}

.status-active {
    background-color: #dcfce7;
    color: #166534;
}

.status-inactive {
    background-color: #fee2e2;
    color: #991b1b;
}
</style>