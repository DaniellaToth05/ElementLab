<script setup lang="ts">

defineProps<{
    icon_path: string;
    text: string;
    selected: boolean;
    route: string;
}>()

</script>

<template>
    <RouterLink class='link' :to="route">
        <div class="container selected_container" v-if="selected">
            <img class="img selected_img" :src = "icon_path">
            <h2 class = "text selected_text"> {{ text }}</h2>
        </div>

        <div class="container" v-if="!selected">
            <img class="img" :src = "icon_path">
            <h2 class = "text"> {{ text }}</h2>
        </div>
    </RouterLink>
</template>


<script>

</script>

<style scoped>

.link{
    width:fit-content;
    border-radius: 10px;
    display: flex;
    justify-content: center;
}

.container{
    width:100%;
    border-radius: 10px;
    display: flex;
    padding: 0.5rem;
    gap: 0.75rem;
    display: flex;
    align-items: center;
    white-space: nowrap;
    margin:1rem;
}

.selected_container{
   /* background: linear-gradient(90deg,rgba(112, 101, 237, 1) 0%, rgba(62, 164, 249, 1) 100%); */
   border-bottom: 2px solid rgba(62, 164, 249, 1);
   border-radius: 0;
}

/* .selected_img{
    filter: brightness(0) invert(1);
} */

.text{
    color: #262626;
    font-size: 1rem;
    font-weight: 500;
    padding-right: 1rem;
}
/* .selected_text{
    color: white;
} */

.img{
    height:80%;
    margin-left: 0.5rem;
}

</style>

