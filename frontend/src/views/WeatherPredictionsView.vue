<script setup lang="ts">
import Button from '../components/Button.vue'
import MapSelect from '../components/MapSelect.vue'
import DateSelect from '../components/DateSelect.vue'
import WeatherWidget from '../components/WeatherWidget.vue'
import {ref} from 'vue'

const show_graph = ref(false)
  function show() {
    show_graph.value = true
  }
</script>

<template>
  <main class="page">
    <h1 class="title">ML Predictions</h1>

    <section class="controls">
      <DateSelect />
      <MapSelect input-mode />

      <div class="buttons">
        <Button content = "Predict Weather" @click = "show"></Button>
      </div>
    </section>

    <section class="content">
      <div v-if = "show_graph" class="widget-wrap">
        <WeatherWidget />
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