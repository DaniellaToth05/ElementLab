<script setup lang="ts">
import Button from '../components/Button.vue'
import MapSelect from '../components/MapSelect.vue'
import DateSelect from '../components/DateSelect.vue'
import WeatherWidget from '../components/WeatherWidget.vue'
import Graph from '../components/Graph.vue'


</script>


<script lang = "ts">
const x_steps: string[] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep']
const y_steps: number[] = [10, 41, 35, 51, 49, 62, 69, 91, 148]
</script>

<template>
  <main class="page">
    <h1 class="title">Visualization Tool</h1>

    <section class="controls">
      <DateSelect />
      <MapSelect />

      <div class="buttons">
        <Button content = "Predict Weather" ></Button>
      </div>
    </section>

    <section class="content">
      <div class="widget-wrap">
        <h1> here should be a graph </h1>
        <Graph graph_title = "High Temp per Month" y_axis = "High Temp (°C)" :x_axis_steps = "x_steps" :y_axis_values = "y_steps"></Graph>
        <!-- <WeatherWidget /> -->
        <h1> here should be a graph </h1>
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
</style>