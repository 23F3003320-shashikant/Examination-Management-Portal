<template>
    <div class="table-container">

        <table class="data-table">

            <!-- Table Header -->
            <thead>
                <tr>
                    <th v-for="column in columns" :key="column">
                        {{ column }}
                    </th>
                </tr>
            </thead>

            <!-- Table Body -->
            <tbody>
                <tr v-for="(row, index) in rows" :key="index">

                   <td v-for="column in columns" v-bind:key="column">

                        <slot
                            v-if="column === 'Actions'"
                            name="actions"
                            v-bind:row="row"
                        ></slot>

                        <StatusBadge
                            v-else-if="column === 'Status' || column === 'Booking Status'"
                            v-bind:status="String(row[column])"
                        />

                        <span v-else>
                            {{ row[column] }}
                        </span>

                    </td>

                </tr>
                <tr v-if="rows.length === 0">
                    <td v-bind:colspan="columns.length" class="empty-row">
                        No data found
                    </td>
                </tr>
            </tbody>

        </table>

    </div>
</template>

<script setup>
import StatusBadge from './StatusBadge.vue'

defineProps({
    columns: {
        type: Array,
        required: true
    },
    rows: {
        type:Array,
        required: true
    }
})
</script>

<style scoped>

/* Table Container */
.table-container {
    width: 100%;
    overflow-x: auto;
}

.data-table {
    width: 100%;
    min-width: 500px;
    border-collapse: collapse;
    background-color: transparent;
}

.data-table th {
    background-color: #f1f5f9;
    color: #475569;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.data-table tbody tr {
    transition: background-color 0.2s;
}

.data-table tbody tr:hover {
    background-color: rgba(79, 70, 229, 0.06);
}

.data-table tbody tr:last-child td {
    border-bottom: none;
}

.data-table td {
    padding: 14px 16px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
}

/* Table Header */
.data-table th {
    background-color: #f8fafc;
    color: #475569;
    font-size: 13px;
    font-weight: 600;
}

/* Table Data */
.data-table td {
    color: #334155;
    font-size: 13px;
}

/* Row Hover */
.data-table tbody tr {
    transition: background-color 0.2s;
}

.data-table tbody tr:hover {
    background-color: #eff6ff;
}

</style>