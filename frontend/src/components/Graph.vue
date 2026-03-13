<!--
Author: Jazz Stocker-Witterick

Usage: Creates graph with given data arrays

Props:
    graph_title: The main graph title (String)
    y-axis: The Y-axis title (String)
    x_axis_steps: The labels across the x axis (Array of Strings)
    y_axis_values: The y values for each x axis value  (Array of Numbers)
    
    note that x axis and y axis values are mapped 1 to 1 so a data point is [x, y] where x = x_axis_steps[i] and y = y_axis_values[i]

Example usage:
    const x_steps: string[] = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep']
    const y_steps: number[] = [10, 41, 35, 51, 49, 62, 69, 91, 148]
    <Graph graph_title = "Title" y_axis = "Y Axis" :x_axis_steps = "x_steps" :y_axis_values = "y_steps"></Graph>
-->

<script setup lang="ts">
    import VueApexCharts from 'vue3-apexcharts'
    import type { ApexOptions } from 'apexcharts'
    import { reactive, computed } from 'vue'
    import { ref } from 'vue'

    const apexchart = VueApexCharts

    const props = defineProps<{
        graph_title: string;
        y_axis: string;
        x_axis_steps: string[];
        y_axis_values: number[];
    }>()

    const series = ref([{
        name: props.y_axis,
        data: props.y_axis_values
    }])


    const chartOptions = ref<ApexOptions>({
        chart: {
            height: 350,
            type: 'line',
            zoom: {
            enabled: false
            }
        },
        dataLabels: {
            enabled: false
        },
        stroke: {
            curve: 'straight'
        },
        title: {
            text: props.graph_title,
            align: 'left'
        },
        grid: {
            row: {
            colors: ['#f3f3f3', 'transparent'],
            opacity: 0.5
            },
        },
        xaxis: {
            categories: props.x_axis_steps,
        }
        })

</script>


<template>

<div id="chart">
    <apexchart 
      type="line" 
      height="500" 
      width="1000"
      :options="chartOptions" 
      :series="series"
    ></apexchart>
  </div>

</template>

<style scoped>

</style>