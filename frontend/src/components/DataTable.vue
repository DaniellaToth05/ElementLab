<script setup lang="ts">
interface WeatherRow {
  station_name: string
  date_time: string
  min_temp_c: number
  max_temp_c: number
  total_precip_mm: number
}

const props = withDefaults(defineProps<{
  showRows: boolean
  data: WeatherRow[]
}>(), {
  data: () => []
})

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-CA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}
</script>

<template>
  <div class="border">
    <div class="hrow">
      <div class="tableHeader"><h1>Date</h1></div>
      <div class="tableHeader"><h1>Precipitation</h1></div>
      <div class="tableHeader"><h1>High</h1></div>
      <div class="tableHeader"><h1>Low</h1></div>
    </div>

    <template v-if="showRows">
      <div v-if="data.length === 0" class="empty">
        No data available.
      </div>
      <div
        v-for="row in data"
        :key="row.date_time"
        class="row"
      >
        <div class="tableBody"><h2>{{ formatDate(row.date_time) }}</h2></div>
        <div class="tableBody"><h2>{{ row.total_precip_mm }}mm</h2></div>
        <div class="tableBody"><h2>{{ row.max_temp_c }}°C</h2></div>
        <div class="tableBody"><h2>{{ row.min_temp_c }}°C</h2></div>
      </div>
    </template>
  </div>
</template>

<style scoped>
h1 {
  color: #262626;
  text-align: center;
  font-weight: 600;
  font-size: 1.5rem;
}
h2 {
  color: #262626;
  text-align: center;
  font-weight: normal;
}
.hrow {
  width: 100%;
  display: flex;
  margin-top: 1rem;
  flex-direction: row;
  margin-left: auto;
  margin-right: auto;
  border-bottom: 1px solid #E5E9EC;
  margin-bottom: 0.5rem;
}
.row {
  width: 95%;
  display: flex;
  flex-direction: row;
  border-bottom: 1px solid #E5E9EC;
  margin-left: auto;
  margin-right: auto;
}
.row:hover {
  background-color: rgb(217, 217, 217);
}
.border {
  border-style: solid;
  border-color: #E5E9EC;
  border-width: 1px;
  border-radius: 5px;
  background: #f5f5f5;
  width: 100%;
  padding-bottom: 20px;
}
.tableHeader {
  margin: 0 0 18px 0;
  font-size: 1rem !important;
  font-weight: 800;
  color: #1f1f1f;
  width: 25%;
}
.tableBody {
  width: 25%;
}
.empty {
  text-align: center;
  padding: 1.5rem 0;
}
</style>