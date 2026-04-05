<script setup lang="ts">

const props = defineProps<{
  showRows: boolean
}>()

</script>

<template>

<div class="border">
    <div class="hrow">
    <div class="tableHeader"><h1>Date</h1></div>
    <div class="tableHeader"><h1>Precipitation</h1></div>
    <div class="tableHeader"><h1>High</h1></div>
    <div class="tableHeader"><h1>Low</h1></div>
    </div>

    <div class="row" v-if="showRows">
    <div class="tableBody"><h2>April 21, 2012</h2></div>
    <div class="tableBody"><h2>1.2mm</h2></div>
    <div class="tableBody"><h2>14ºC</h2></div>
    <div class="tableBody"><h2>7ºC</h2></div>
    </div>
    <div class="row" v-if="showRows">
    <div class="tableBody"><h2>April 22, 2012</h2></div>
    <div class="tableBody"><h2>0mm</h2></div>
    <div class="tableBody"><h2>12ºC</h2></div>
    <div class="tableBody"><h2>4ºC</h2></div>
    </div>
    <div class="row" v-if="showRows">
    <div class="tableBody"><h2>April 23, 2012</h2></div>
    <div class="tableBody"><h2>0.6mm</h2></div>
    <div class="tableBody"><h2>18ºC</h2></div>
    <div class="tableBody"><h2>10ºC</h2></div>
    </div>
</div>


</template>


<style scoped>

h1 {
    color: #262626;
    text-align: center;
    font-weight:600;
    font-size: 1.5rem;
}
h2 {
    color: #262626;
    text-align: center;
    font-weight: normal;
}

.hrow {
    width:100%;
    display:flex;
    margin-top: 1rem;
    flex-direction: row;
    /* justify-content: space-between; */
    /* align-items: space-between; */
    margin-left: auto;
    margin-right: auto;
    border-bottom: 1px solid #aaaaaa;
    margin-bottom: 0.5rem;
}
.row {
    width:95%;
    display:flex;
    flex-direction:row;
    border-bottom: 1px solid #E5E9EC;
    margin-left: auto;
    margin-right: auto;
}
.row:hover{
    background-color: rgb(217, 217, 217);
}
.border {
    border-style: solid;
    border-color: #E5E9EC;
    border-width: 1px;
    border-radius: 5px;
    background: #F5F5F5;
    width:100%;
    padding-bottom: 20px;
}
.tableHeader {
  margin: 0 0 18px 0;
  font-size: 1rem!important;
  font-weight: 800;
  color: #1f1f1f;
  width:25%
}

.tableBody{
    width:25%;
}

</style>