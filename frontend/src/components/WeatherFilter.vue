<template>
    <div>
        <div class="header">
            <div class="add_filter">
                <select v-model="selectedType" class="filter_select">
                    <option value="">Add a filter...</option>
                    <option v-for="type in types" :key="type.value" :value="type.value">
                        {{ type.label }}
                    </option>
                </select>

                <button class="add-btn" @click="addFilter">
                    <span class="add-icon">+</span> Add
                </button>
            </div>
        </div>

        <div class="filters-container">
            <div v-for="filter in filters" :key="filter.id" class="filter_card">
                <div class="filter_card_header">
                    <div>
                        <span class="filter-label">{{ filterMeta[filter.type].label }} ({{ filterMeta[filter.type].unit }})</span>
                    </div>
                    <button class="delete_btn" @click="removeFilter(filter.id)" title="Remove filter">
                        ✕
                    </button>
                </div>

                <div class="filter_card_body">
                    <div class="range_field">
                        <label class="range_label">Min</label>
                        <div class="input_wrapper">
                            <input v-model.number="filter.min" type="number" class="range_input"
                                :placeholder="filterMeta[filter.type].minPlaceholder" />
                        </div>
                    </div>
                    <div class="range-divider">—</div>
                    <div class="range_field">
                        <label class="range_label">Max</label>
                        <div class="input_wrapper">
                            <input v-model.number="filter.max" type="number" class="range_input"
                                :placeholder="filterMeta[filter.type].maxPlaceholder" />

                        </div>
                    </div>
                </div>
            </div>
        </div>

    </div>
</template>

<script setup>
import { ref } from 'vue'

const filterMeta = {
    precipitation: {
        label: 'Precipitation',
        unit: 'mm',
        minPlaceholder: '0',
        maxPlaceholder: '100',
    },
    highTemp: {
        label: 'High Temp',
        unit: '°C',
        minPlaceholder: '0',
        maxPlaceholder: '50',
    },
    lowTemp: {
        label: 'Low Temp',
        unit: '°C',
        minPlaceholder: '-30',
        maxPlaceholder: '20',
    },
}

const types = [
    { value: 'precipitation', label: 'Precipitation' },
    { value: 'highTemp', label: 'High Temp' },
    { value: 'lowTemp', label: 'Low Temp' },
]

const filters = ref([])
const selectedType = ref('')

let nextId = 1

function addFilter() {
    if (!selectedType.value) return
    filters.value.push({
        id: nextId++,
        type: selectedType.value,
        min: null,
        max: null,
    })
}

function removeFilter(id) {
    filters.value = filters.value.filter(f => f.id !== id)
}
</script>

<style scoped>
.panel-title {
    font-size: 1.6rem;
    font-weight: 700;
    color: #fff;
    margin: 0 0 24px;
}

.add_filter {
    display: flex;
    gap: 10px;
    margin-bottom: 32px;
}

.filter_select {
    flex: 1;
    background: #F5F5F5;
    border: 1px solid #e8e6f0;
    color: black;
    padding: 10px 14px;
    border-radius: 10px;
    outline: none;
    cursor: pointer;
}


.add-btn {
    background: rgb(31, 31, 31);
    color: #fff;
    border: none;
    padding: 10px 15px;
    border-radius: 10px;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    display: flex;
    align-items: center;
    gap: 6px;
}


.filters-container {
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.filter_card {
    background: #F5F5F5;
    border: 1px solid #e8e6f0;
    border-radius: 10px;
    overflow: hidden;
    margin-bottom:1rem;
    margin-top: -1rem;
}

.filter_card_header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 16px 1px;
}

.filter-label {
    font-weight: 700;
    letter-spacing: 0.01em;
    color: rgb(31, 31, 31);
}

.delete_btn {
    background: transparent;
    border: none;
    color: rgb(31, 31, 31);
    width: 28px;
    height: 28px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
}

.filter_card_body {
    display: flex;
    align-items: flex-end;
    gap: 12px;
    padding: 4px 16px 16px;
}

.range_field {
    display: flex;
    flex-direction: column;
    gap: 5px;
    flex: 1;
}

.range_label {
    margin-bottom: -10px;
    color: rgb(31, 31, 31);
}

.input_wrapper {
    display: flex;
    align-items: center;
    background: #F5F5F5;
    border: 1px solid #e8e6f0;
    border-radius: 8px;
    overflow: hidden;
}

.range_input {
    background: transparent;
    border: none;
    color: rgb(31, 31, 31);
    padding: 8px 10px;
    width: 100%;
    outline: none;
}

</style>