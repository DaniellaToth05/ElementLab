<script setup lang="ts">
import App from '@/App.vue';
import TheWelcome from '../components/TheWelcome.vue'
import Navbar from '../components/Navbar.vue'

</script>

<template>
  <main> 
    <div class="homepage">
      <img src="../assets/Sunny_Cloud.svg" alt="Main Page Icon">
      <div class="right_col">
        <img class="logo" src="../assets/Vector_Logo.svg" alt="Element Lab Logo">
        <h2 class="text">Welcome to Element Lab, an all in one weather data app, with features to explore historical data, along with Machine-Learning based predictions.</h2>
      </div>
    </div>
  </main>
</template>

<style scoped>

.homepage{
  margin-top:10%;
  width: 100%;
  height: 100%;
  background: #F5F5F5;
  display:flex;
  justify-content: center;
  align-items: center;
}

.text{
  color: #262626;
  font-size: 1rem;
  font-weight: 500;
  overflow: wrap;
}

.right_col{
  width: 50%;
}

.logo{
  width: 100%;
}



</style>