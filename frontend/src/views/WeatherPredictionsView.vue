<script setup lang="ts">
import Navbar from '../components/Navbar.vue'
import Button from '../components/Button.vue'
import MapSelect from '../components/MapSelect.vue'
import DateSelect from '../components/DateSelect.vue'
import WeatherWidget from '../components/WeatherWidget.vue'
</script>

<template>
  <main class="page">

    <Navbar />
    
    <section class="controls">
      <MapSelect />
      <DateSelect />

      <div class="buttons">
        <Button>Predict</Button>
        <Button>Reset</Button>
      </div>
    </section>

    <!-- Weather Widget -->
    <section class="content">
      <WeatherWidget />
    </section>

  </main>
</template>

<style scoped>

.page{
  min-height:100vh;
  background:#F5F5F5;
  display:flex;
  flex-direction:column;
}

.controls{
  display:flex;
  align-items:center;
  gap:16px;
  padding:24px 40px;
  flex-wrap:wrap;
}

.buttons{
  margin-left:auto;
  display:flex;
  gap:12px;
}

.content{
  flex:1;
  display:flex;
  justify-content:center;
  align-items:flex-start;
  padding:40px;
}

.content :deep(*) {
  max-width:420px;
  width:100%;
}

</style>