<template>
    <button class="app-button">
        {{ content }}
    </button>
</template>

<script>
export default {
    name: 'AppButton',

    props: {
        content: String
    }
}
</script>

<style scoped>
.app-button {
    background: linear-gradient(90deg, #7065ED, #3EA4F9);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 14px 24px;
    font-size: 18px;
    cursor: pointer;
}
</style>