<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
import HelloWorld from './components/HelloWorld.vue'
<<<<<<< HEAD
=======
import DataTable from './components/DataTable.vue'
import Navbar from './components/Navbar.vue';
>>>>>>> origin/main

</script>

<template>
  <div class="layout_wrapper">
    <Navbar />

    <RouterView />
  </div>
</template>

<style scoped>

.layout_wrapper{
  display: grid;
  grid-template-columns: 20% 1fr;
  min-height: 100vh;
}

</style>
