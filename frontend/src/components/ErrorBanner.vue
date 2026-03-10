<template>
  <div class="error-banner">
    <div class="message">{{ message }}</div>
    <button class="close-btn" @click="$emit('clear')">Close</button>
  </div>
</template>

<script>
export default {
  props: {
    message: String
  }
};
</script>

<style scoped>
.error-banner {
  background: #EBEBEB;
  color: #262626;
  padding: 20px;
  border: 1px solid #EBEBEB;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  width: fit-content;
  margin: 10px auto;
}

.message {
  margin-bottom: 12px;
  font-weight: bold;
}

.close-btn {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  background: linear-gradient(to right, #7065ed, #3ea4f9);
  color: white;
  cursor: pointer;
  font-weight: bold;
  transition: all 0.2s ease;
}

.close-btn:hover {
  filter: brightness(1.3);
}
</style>