<template>

    <div class="historicalPage">
    <h1 class="title">Historical Data</h1>
    <div class="buttonBar">
        <div class="searchTools">
          <DateSelect></DateSelect>
          <MapSelect input-mode></MapSelect>
        </div>
        <div class="button"><Button @click="show" content="Search"></Button></div> 
    </div>
    
    <DataTable :show-rows="searched"></DataTable>
    
    </div>
</template>

<script setup lang="ts">
import Button from '@/components/Button.vue';
import DataTable from '@/components/DataTable.vue';
import DateSelect from '@/components/DateSelect.vue';
import MapSelect from '@/components/MapSelect.vue'
import { ref } from 'vue'

const searched = ref(false)

function show() {
  searched.value = true;
}
</script>

<style scoped>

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