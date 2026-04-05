<template>
  <VueDatePicker
    v-model="selectedDate"
    :range="isRange"
    format="yyyy-MM-dd"
    :placeholder="isRange ? 'Choose a date range' : 'Choose a date'"
    :time-config="{ enableTimePicker: false }"
  />
</template>

<script setup lang="ts">
import { VueDatePicker } from '@vuepic/vue-datepicker';
import '@vuepic/vue-datepicker/dist/main.css';
import { computed } from 'vue';

export type DateValue = Date | [Date, Date] | null;

const props = withDefaults(defineProps<{
  modelValue?: DateValue;
  isRange?: boolean;
}>(), {
  isRange: true,
});

const emit = defineEmits<{
  (e: 'update:modelValue', value: DateValue): void;
}>();

const selectedDate = computed({
  get: () => props.modelValue ?? null,
  set: (value: DateValue) => emit('update:modelValue', value),
});

const isRange = computed(() => props.isRange);

</script>

<style scoped>

</style>