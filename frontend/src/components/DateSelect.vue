<template>
    <VueDatePicker
    v-model="dateRange"
    range
    format="yyyy-MM-dd"
    placeholder="Choose a date range"
    :time-config="{ enableTimePicker: false }"
  />
    
</template>

<script setup lang = ts>
import { VueDatePicker } from '@vuepic/vue-datepicker';
import '@vuepic/vue-datepicker/dist/main.css'
import { ref } from 'vue';

const dateRange = ref(null)

</script>

<style scoped>

</style>