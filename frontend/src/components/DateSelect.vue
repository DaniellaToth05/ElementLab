<template>
    <VueDatePicker
    v-model="dateRange"
    range
  />
    
</template>

<script setup>
import { VueDatePicker } from '@vuepic/vue-datepicker';
import '@vuepic/vue-datepicker/dist/main.css'
import { ref } from 'vue';

const dateRange = ref(null)

</script>

<style scoped>

</style>