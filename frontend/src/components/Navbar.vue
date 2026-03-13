<script setup lang="ts">
    import NavButton from './NavButton.vue';
    import { ref } from 'vue'
    import HomeIcon from '../assets/Home.svg'
    import VisualizationIcon from "../assets/Visualization_Tool.svg"
    import MLIcon from "../assets/ML_Predictions.svg"
    import HistoricalIcon from "../assets/Historical_Data.svg"
    
    const selectedTrue = ref(true)
    const selectedFalse = ref(false)

    const selectedTab = ref('Home')

    const select = (tabName: string) => {
        selectedTab.value = tabName
    }
    
</script>

<template>
    <div class="navbar">
        <img class="logo" src = '../assets/Vector_Logo.svg' alt="Element Lab Logo">

        <div class= "nav_btns">
            <NavButton 
                :icon_path = "HomeIcon" 
                text="Home"
                :selected= "selectedTab === 'Home'"
                @click="select('Home')"
                route='/'/>
            <NavButton 
                :icon_path = "VisualizationIcon"
                text="Visualization Tool"
                :selected= "selectedTab === 'Visualization Tool'"
                @click="select('Visualization Tool')"
                route='/visualization' />
            <NavButton 
                :icon_path = "MLIcon" 
                text="ML Predictions" 
                :selected="selectedTab === 'ML Predictions'"
                @click="select('ML Predictions')"
                route='/ml' />
            <NavButton 
                :icon_path = "HistoricalIcon"
                text="Historical Data"
                :selected="selectedTab === 'Historical Data'"
                @click="select('Historical Data')"
                route='/historical' />
        </div>

    </div>
</template>


<style scoped>

.navbar{
    border-right: 1px solid #E5E9EC;
    background: white;
    width: 100%; 
    display: flex;
    flex-direction: column;
}

.logo{
    width: 90%;
    margin: 4rem auto 3rem auto;
}

.nav_btns{
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
}

</style>

