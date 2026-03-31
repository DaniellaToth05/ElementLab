<script setup lang="ts">
import Button from '../components/Button.vue'
import MapSelect from '../components/MapSelect.vue'
import DateSelect from '../components/DateSelect.vue'
import WeatherWidget from '../components/WeatherWidget.vue'
import FilterArea from '@/components/FilterArea.vue'
import {ref} from 'vue'

const show_graph = ref(false)
  function show() {
    show_graph.value = true
  }

</script>

<template>
  <main class="page">
    <FilterArea class="filter" :show_limits="false" button_text="Predict Weather"/>

    <div class="main_content">
      <h1 class="title">ML Predictions</h1>

      <section class="content">
        <div class="widget-wrap">
          <WeatherWidget />
        </div>
        <!-- <div class="default_div" v-else>
          <h2 class="default_msg">Select a Date Range and Location to Predict Conditions</h2>
        </div> -->
      </section>
    </div>
  </main>
</template>

<style scoped>

.main_content{
  margin-left: 2rem;
}

.default_msg{
  margin: 0 auto;
}

.page {
  min-height: 100vh;
  background: #f5f5f5;
  display: flex;
  flex-direction: column;
  padding: 28px 34px;
  box-sizing: border-box;

  display: grid;
  grid-template-columns: 20% 1fr;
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