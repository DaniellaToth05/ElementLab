<template>

    <div class="historicalPage">
    <div class="buttonBar">
        <div class="searchTools">
        <div class="button"><DateSelect></DateSelect></div>
        <div class="button"><DateSelect></DateSelect></div>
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
import { ref } from 'vue'

const searched = ref(false)

function show() {
  searched.value = true;
}
</script>

<style scoped>

.historicalPage{
  display: flex;
  flex-direction: column;
  width: 90%;
  height: 100%;
  background: #F5F5F5;
  justify-content: center;
  align-items: center;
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
    display: flex;
}
/* .button{
    width:50%
} */
</style>