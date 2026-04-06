<script setup lang="ts">
    import { ref } from 'vue'
    import DateSelect from './DateSelect.vue';
    import MapSelect, { type SelectedLocation } from './MapSelect.vue';
    import Button from './Button.vue';
    import WeatherFilter from './WeatherFilter.vue';

    const selectedRange = ref<[Date, Date] | null>(null);
    const selectedLocation = ref<SelectedLocation | null>(null);

    defineProps<{
        button_text: string;
        show_limits: boolean;
    }>()

    const emit = defineEmits<{
        (e: 'search', payload: {
            lat: number;
            lon: number;
            start: string;
            end: string;
        }): void;
    }>()

    function onLocationSelected(location: SelectedLocation) {
        selectedLocation.value = location;
    }

    function handleSearch() {
        if (!selectedRange.value || !selectedLocation.value) return;

        const [startDate, endDate] = selectedRange.value;

        emit('search', {
            lat: selectedLocation.value.lat,
            lon: selectedLocation.value.lng,
            start: startDate.toISOString().substring(0, 10),
            end: endDate.toISOString().substring(0, 10),
        });
    }
</script>

<template>
    <div class="filter">  
        <h2>Filter and select</h2>
        <DateSelect class="input" v-model="selectedRange" />
        <MapSelect class="input" input-mode @location-selected="onLocationSelected" />

        <div v-if="show_limits">
            <WeatherFilter></WeatherFilter>
        </div>

        <Button :content = "button_text" @click="handleSearch"></Button>
    </div>
</template>


<style scoped>

h2{
    font-weight: 600;
}

.filter{
    width: fit-content;
    height: fit-content;
    background: rgb(255, 255, 255);
    border: 1px solid #E5E9EC;
    border-radius: 10px;
    padding: 10px;
}

.input{
    margin: 1rem 0;
}

</style>

