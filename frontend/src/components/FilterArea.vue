<script setup lang="ts">
    import { ref } from 'vue'
    import DateSelect, { type DateValue } from './DateSelect.vue';
    import MapSelect, { type SelectedLocation } from './MapSelect.vue';
    import Button from './Button.vue';

    const selectedRange = ref<DateValue>(null);
    const selectedLocation = ref<SelectedLocation>;
import WeatherFilter from './WeatherFilter.vue';

    defineProps<{
        button_text: string;
        show_limits: boolean;
    }>()

</script>

<template>
    <div class="filter">  
        <h2>Filter and select</h2>
        <DateSelect class="input" v-model="selectedRange" />
        <MapSelect class="input" input-mode v-model="selectedLocation" />

        <div v-if="show_limits">
            <WeatherFilter></WeatherFilter>
        </div>

        <Button :content = "button_text"></Button>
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

