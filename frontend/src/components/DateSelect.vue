<template>
    <VueDatePicker
    v-model="dateRange"
    range
    format="yyyy-MM-dd"
    placeholder="Choose a date range"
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