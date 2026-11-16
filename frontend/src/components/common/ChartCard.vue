<template>
    <div class="chart-card">
        <h3>{{ title }}</h3>

        <p v-if="!hasData" class="chart-empty">No data yet</p>

        <div v-else class="chart-box">
            <canvas ref="canvas"></canvas>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
    title: { type: String, required: true },
    type: { type: String, default: 'bar' },          // bar | line | doughnut
    labels: { type: Array, default: () => [] },
    values: { type: Array, default: () => [] },
    max: { type: Number, default: undefined }        // e.g. 100 for percentage charts
})

const canvas = ref(null)
let chart = null

const palette = ['#2563eb', '#16a34a', '#f59e0b', '#dc2626', '#7c3aed', '#0891b2']
const hasData = computed(() => props.values.some(value => value))

const draw = async () => {
    if (chart) {
        chart.destroy()
        chart = null
    }
    await nextTick()
    if (!canvas.value || !hasData.value) return

    const circular = props.type === 'doughnut'
    chart = new Chart(canvas.value, {
        type: props.type,
        data: {
            labels: props.labels,
            datasets: [{
                label: props.title,
                data: props.values,
                backgroundColor: circular ? palette : '#2563eb',
                borderColor: '#2563eb',
                borderWidth: props.type === 'line' ? 2 : 0,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: circular } },
            scales: circular ? {} : {
                y: { beginAtZero: true, max: props.max, ticks: { precision: 0 } }
            }
        }
    })
}

watch(() => [props.labels, props.values], draw, { deep: true })
onMounted(draw)
onBeforeUnmount(() => {
    if (chart) chart.destroy()
})
</script>

<style scoped>
.chart-card {
    background-color: var(--white);
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    padding: 20px;
}

.chart-card h3 {
    margin-bottom: 15px;
    font-size: 16px;
}

.chart-box {
    position: relative;
    height: 260px;
}

.chart-empty {
    color: var(--muted-color);
    padding: 40px 0;
    text-align: center;
}
</style>