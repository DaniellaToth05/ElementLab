<template></template>
<!-- <template>

    <div class="historicalPage">
    <FilterArea class="filter" :show_limits="true" button_text="View Data"></FilterArea>

    <div class="main_container">
      <h1 class="title">Historical Data</h1>
      
      <DataTable :show-rows="searched"></DataTable>
      
    </div>
    
    </div>
</template>

<script setup lang="ts">
import Button from '@/components/Button.vue';
import DataTable from '@/components/DataTable.vue';
import DateSelect from '@/components/DateSelect.vue';
import FilterArea from '@/components/FilterArea.vue';
import MapSelect from '@/components/MapSelect.vue'
import { ref } from 'vue'

const searched = ref(false)

function show() {
  searched.value = true;
}
</script>

<style scoped>

.main_container{
  padding-left: 2rem;
}

.title {
  margin: 0 0 18px 0;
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
  /* justify-content: center; */
  /* align-items: center; */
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

</style> -->