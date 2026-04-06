<template></template>
<!-- <script setup lang="ts">
import Button from '../components/Button.vue'
import MapSelect, { type SelectedLocation } from '../components/MapSelect.vue'
import DateSelect from '../components/DateSelect.vue'
import Graph from '../components/Graph.vue'
import {ref} from 'vue'

const selectedRange = ref<[Date, Date] | null>(null);
const selectedLocation = ref<SelectedLocation>;
</script>


<script lang = "ts">

const show_graph = ref(false)
function show() {
    show_graph.value = true
}
const x_steps: string[] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
const y_steps: number[] = [0, 0, 4, 9, 17, 22, 25, 24, 22, 14, 8, 1]
</script>

<template>
  <main class="page">
    <h1 class="title">Visualization Tool</h1>

    <section class="controls">
      <DateSelect v-model="selectedRange" />
      <MapSelect input-mode v-model="selectedLocation"/>

      <div class="buttons">
        <Button content = "Generate Graph" @click = "show">

        </Button>
      </div>
    </section>

    <section class="content">
      <div class="widget-wrap">
        <Graph v-if = "show_graph" graph_title = "Average Daily High Temp per Month" y_axis = "High Temp (°C)" :x_axis_steps = "x_steps" :y_axis_values = "y_steps"></Graph>
      </div>
    </section>
  </main>
</template>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  display: flex;
  flex-direction: column;
  padding: 28px 34px;
  box-sizing: border-box;
}

.title {
  margin: 0 0 18px 0;
  font-size: 26px;
  font-weight: 800;
  color: #1f1f1f;
}

.controls {
  display: grid;
  grid-template-columns: 280px 320px 1fr;
  align-items: center;
  gap: 18px;
  margin-bottom: 18px;
}

.buttons {
  justify-self: end;
}

.content {
  width: 100%;
}

.widget-wrap {
  width: 100%;
}

@media (max-width: 1000px) {
  .controls {
    grid-template-columns: 1fr;
  }

  .buttons {
    justify-self: start;
  }
}
</style> -->