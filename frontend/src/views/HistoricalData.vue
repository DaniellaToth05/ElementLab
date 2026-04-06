<template>
  <div class="historicalPage">
    <FilterArea
      class="filter"
      :show_limits="false"
      button_text="View Data"
      @search="fetchHistoricalData"
    />

    <div class="main_container">
      <div class="header">
        <h1 class="title">Historical Data</h1>
        <div class="toggle_wrap">
          <button :class="['toggle_btn', view === 'chart' && 'active']" @click="view = 'chart'">Chart</button>
          <button :class="['toggle_btn', view === 'table' && 'active']" @click="view = 'table'">Table</button>
        </div>
      </div>

      <div v-if="loading" class="status_div centered">
        <div class="spinner-wrap">
          <div class="spinner">
            <div class="spinner-ring"></div>
            <div class="spinner-ring spinner-ring--2"></div>
            <div class="spinner-ring spinner-ring--3"></div>
          </div>
        </div>
        <h2 class="status_msg">Loading...</h2>
      </div>

      <div v-else-if="error" class="status_msg error">{{ error }}</div>

      <template v-else-if="rows.length">
        <div v-if="view === 'table'">
          <DataTable :show-rows="true" :data="rows" />
        </div>

        <div v-else-if="view === 'chart'">
          <div class="button_container">
            <div @click="toggleLine('precipitation')" :class="['chart_var', 'purple', { 'active_line_purple': isActive('precipitation') }]">
              <div class="dot" style="background-color: #7065ED"></div>
              <p :class="{ 'active_text': isActive('precipitation') }">Precipitation</p>
            </div>
            <div @click="toggleLine('high_temp')" :class="['chart_var', 'blue', { 'active_line_blue': isActive('high_temp') }]">
              <div class="dot" style="background-color: #3EA4F9"></div>
              <p :class="{ 'active_text': isActive('high_temp') }">High Temp</p>
            </div>
            <div @click="toggleLine('low_temp')" :class="['chart_var', 'green', { 'active_line_green': isActive('low_temp') }]">
              <div class="dot" style="background-color: #12DDC9"></div>
              <p :class="{ 'active_text': isActive('low_temp') }">Low Temp</p>
            </div>
            <div @click="toggleLine('avg_temp')" :class="['chart_var', 'orange', { 'active_line_orange': isActive('avg_temp') }]">
              <div class="dot" style="background-color: #FFB224"></div>
              <p :class="{ 'active_text': isActive('avg_temp') }">Average Temp</p>
            </div>
          </div>

          <Graph
            graph_title="Historical Weather Data"
            y_axis="Value"
            :x_axis_steps="xSteps"
            :datasets="activeDatasets"
          />
        </div>
      </template>

      <div v-else-if="hasSearched" class="status_msg">No data found for the selected range.</div>

      <div v-else class="status_div centered">
        <h2 class="default_msg">Select a Date Range and Location to View Data</h2>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import DataTable from '@/components/DataTable.vue'
import FilterArea from '@/components/FilterArea.vue'
import Graph from '@/components/Graph.vue'
import { ref, computed } from 'vue'

interface WeatherRow {
  station_name: string
  date_time: string
  min_temp_c: number
  max_temp_c: number
  total_precip_mm: number
}

interface Dataset {
  key: string
  label: string
  color: string
  values: number[]
}

const view = ref<'chart' | 'table'>('chart')
const rows = ref<WeatherRow[]>([])
const lines = ref<string[]>(['high_temp'])
const loading = ref(false)
const error = ref<string | null>(null)
const hasSearched = ref(false)

async function fetchHistoricalData(params: {
  lat: number
  lon: number
  start: string
  end: string
  limit?: number
}) {
  loading.value = true
  error.value = null
  hasSearched.value = true
  rows.value = []

  try {
    const url = new URL('http://localhost:8000/historical')
    url.searchParams.set('startDate', params.start)
    url.searchParams.set('endDate', params.end)
    url.searchParams.set('tLat', String(params.lat))
    url.searchParams.set('tLon', String(params.lon))
    url.searchParams.set('limit', String(params.limit ?? 500))

    const res = await fetch(url.toString())
    if (!res.ok) throw new Error(`Server error: ${res.status}`)

    rows.value = await res.json()
  } catch (e: any) {
    error.value = e.message ?? 'Failed to fetch data.'
  } finally {
    loading.value = false
  }
}

const xSteps = computed(() =>
  rows.value.map(r => {
    const date = new Date(r.date_time)
    return `${date.getMonth() + 1}/${date.getDate()}`
  })
)

const allDatasets = computed<Dataset[]>(() => [
  {
    key: 'precipitation',
    label: 'Precipitation (mm)',
    color: '#7065ED',
    values: rows.value.map(r => r.total_precip_mm),
  },
  {
    key: 'high_temp',
    label: 'High Temp (°C)',
    color: '#3EA4F9',
    values: rows.value.map(r => r.max_temp_c),
  },
  {
    key: 'low_temp',
    label: 'Low Temp (°C)',
    color: '#12DDC9',
    values: rows.value.map(r => r.min_temp_c),
  },
  {
    key: 'avg_temp',
    label: 'Avg Temp (°C)',
    color: '#FFB224',
    values: rows.value.map(r => (r.min_temp_c + r.max_temp_c) / 2),
  },
])

const activeDatasets = computed(() =>
  allDatasets.value.filter(d => lines.value.includes(d.key))
)

function toggleLine(value: string) {
  const index = lines.value.indexOf(value)
  if (index === -1) lines.value.push(value)
  else lines.value.splice(index, 1)
}

function isActive(value: string) {
  return lines.value.includes(value)
}
</script>

<style scoped>

.spinner-wrap {
  position: relative;
  width: 64px;
  height: 64px;
}

.spinner {
  width: 64px;
  height: 64px;
  position: relative;
}

.spinner-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: #3EA4F9;
  animation: spin 1s linear infinite;
}

.spinner-ring--2 {
  inset: 8px;
  border-top-color: #5587F3;
  animation-duration: 1.4s;
  animation-direction: reverse;
}

.spinner-ring--3 {
  inset: 16px;
  border-top-color: #7065ED;
  animation-duration: 1.8s;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.status_div {
  width: 100%;
}

.status_div.centered {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 280px;
  gap: 16px;
}

/* .status_msg {
  margin: 0;
  font-size: 1.1rem;
  color: #555;
  text-align: center;
  font-weight: 500;
} */

.default_msg {
  margin: 0;
  font-size: 1.1rem;
  color: #262626;
  text-align: center;
}

p{
    -webkit-user-select: none; 
    -moz-user-select: none;
    -ms-user-select: none;
    user-select: none;
}
.active_text{
    font-weight: 600;
    /* color: #F5F5F5; */
}

.dot{
    margin-right: 0.5rem;
    height:1rem;
    width: 1rem;
    border-radius: 9999px;
}

.active_line_purple{
    background-color: #7065ed7e;
    border: none;
}
.active_line_blue{
    background-color: #3ea5f98f;
}
.active_line_green{
    background-color: #12ddc983;
}
.active_line_orange{
    background-color: #ffb22480;
}


.button_container{
    display:flex;
    gap:0.5rem;
    margin-bottom: 1rem;
}

.chart_var{
    display: flex;
    justify-content: center;
    align-items: center;
    padding:5px 7px;
    border-radius: 10px;
    /* border: 1px solid rgb(31, 31, 31); */
}

.purple{
    border: 1px solid #7065ED;
}
.blue{
    border: 1px solid #3EA4F9;
}
.green{
    border: 1px solid #12DDC9;
    color: black;
}
.orange{
    border: 1px solid #FFB224;
}

.header{
    display:flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.5rem;
}

.toggle_btn{
    margin: auto 10px;
    border-radius: 5px;
    width: 5rem;
    padding: 5px;
    border: 1px solid rgb(31, 31, 31);
    font-weight: 700;
}
.toggle_btn.active{
    background-color: rgb(31, 31, 31);
    color: #F5F5F5;
}

.main_container{
  padding-left: 2rem;
}

.title {
  margin: auto 0;
  font-size: 26px;
  font-weight: 800;
  color: #1f1f1f;

}

.historicalPage{
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  background: #F5F5F5;
  padding: 28px 34px;
  margin: 0 auto;

  display: grid;
  grid-template-columns: 20% 1fr;
}

.buttonBar{
  width: 100%;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
}
.searchTools {
  display: grid;
  grid-template-columns: 280px 320px 1fr;
  align-items: center;
  gap: 18px;
  margin-bottom: 18px;
}

</style>