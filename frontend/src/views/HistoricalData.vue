<template>

    <div class="historicalPage">
    <FilterArea class="filter" :show_limits="true" button_text="View Data"></FilterArea>

    <div class="main_container">
        <div class="header">
            <h1 class="title">Historical Data</h1>
            <div class="toggle_wrap">
                <button :class="['toggle_btn', view === 'chart' && 'active']" @click="view = 'chart'">Chart</button>
                <button :class="['toggle_btn', view === 'table' && 'active']" @click="view = 'table'">Table</button>
            </div>
        </div>
      
        <div v-if="view == 'table'">
            <DataTable :show-rows="true" />
        </div>
        <div v-else-if="view == 'chart'">
            <div class="button_container">
                <div @click="toggleLine('precipitation')" :class="['chart_var', 'purple', {'active_line_purple': isActive('precipitation')}]">
                    <div class="dot" style="background-color: #7065ED"></div>
                    <p :class= "{'active_text': isActive('precipitation')}">Precipitation</p>
                </div>
                <div @click="toggleLine('high_temp')" :class="['chart_var', 'blue', {'active_line_blue': isActive('high_temp')}]">
                    <div class="dot" style="background-color: #3EA4F9"></div>
                    <p :class= "{'active_text': isActive('high_temp')}">High Temp</p>
                </div>
                <div @click="toggleLine('low_temp')" :class="['chart_var', 'green', {'active_line_green': isActive('low_temp')}]">
                    <div class="dot" style="background-color: #12DDC9"></div>
                    <p :class= "{'active_text': isActive('low_temp')}">Low Temp</p>
                </div>
                <div @click="toggleLine('avg_temp')" :class="['chart_var', 'orange', {'active_line_orange': isActive('avg_temp')}]">
                    <div class="dot" style="background-color: #FFB224"></div>
                    <p :class= "{'active_text': isActive('avg_temp')}">Average Temp</p>
                </div>
            </div>
            <Graph graph_title = "Average Daily High Temp per Month" y_axis = "High Temp (°C)" :x_axis_steps = "x_steps" :y_axis_values = "y_steps"></Graph>
        </div>
      
    </div>
    
    </div>
</template>

<script setup lang="ts">
import Button from '@/components/Button.vue';
import DataTable from '@/components/DataTable.vue';
import DateSelect from '@/components/DateSelect.vue';
import FilterArea from '@/components/FilterArea.vue';
import MapSelect from '@/components/MapSelect.vue'
import Graph from '@/components/Graph.vue';
import { ref } from 'vue'

const searched = ref(false)

const view = ref('chart')

function show() {
  searched.value = true;
}

const lines = ref<string[]>([]);

function toggleLine(value: string): void {
    const index = lines.value.indexOf(value);

    if (index === -1) {
        lines.value.push(value);
    } else {
        lines.value.splice(index, 1);
    }
}

function isActive(value: string): boolean {
    return lines.value.includes(value);
}

const x_steps: string[] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
const y_steps: number[] = [0, 0, 4, 9, 17, 22, 25, 24, 22, 14, 8, 1]
</script>

<style scoped>

p{
    -webkit-user-select: none; 
    -moz-user-select: none;
    -ms-user-select: none;
    user-select: none;
}
.active_text{
    font-weight: 600;
    /* color: #F5F5F5; */
}

.dot{
    margin-right: 0.5rem;
    height:1rem;
    width: 1rem;
    border-radius: 9999px;
}

.active_line_purple{
    background-color: #7065ed7e;
    border: none;
}
.active_line_blue{
    background-color: #3ea5f98f;
}
.active_line_green{
    background-color: #12ddc983;
}
.active_line_orange{
    background-color: #ffb22480;
}


.button_container{
    display:flex;
    gap:0.5rem;
    margin-bottom: 1rem;
}

.chart_var{
    display: flex;
    justify-content: center;
    align-items: center;
    padding:5px 7px;
    border-radius: 100px;
    /* border: 1px solid rgb(31, 31, 31); */
}

.purple{
    border: 1px solid #7065ED;
}
.blue{
    border: 1px solid #3EA4F9;
}
.green{
    border: 1px solid #12DDC9;
    color: black;
}
.orange{
    border: 1px solid #FFB224;
}

.header{
    display:flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.5rem;
}

.toggle_btn{
    margin: auto 10px;
    border-radius: 5px;
    width: 5rem;
    padding: 5px;
    border: 1px solid rgb(31, 31, 31);
    font-weight: 700;
}
.toggle_btn.active{
    background-color: rgb(31, 31, 31);
    color: #F5F5F5;
}

.main_container{
  padding-left: 2rem;
}

.title {
  margin: auto 0;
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

</style>