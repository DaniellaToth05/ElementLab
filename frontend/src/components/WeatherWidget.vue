<template>
  <div class="widget">
    <div class="summary">
      <div class="iconWrap" aria-hidden="true">
        <img class="icon" src = "../assets/Light_Rain.svg">
        <!-- <IconLightRain /> -->
      </div>

      <div class="main">
        <h3 class="temp">{{ temp_low }}°   -   {{ temp_high}}°</h3>
        <div class="overview">{{ overview }}</div>
      </div>
    </div>

    <div class="stats">
      <div class="line">
        <span class="k">Chance of Precipitation:</span>
        <span class="v">{{ precipitation }}</span>
      </div>
      <div class="line">
        <span class="k">High:</span>
        <span class="v">{{ temp_high }}°</span>
      </div>
      <div class="line">
        <span class="k">Low:</span>
        <span class="v">{{ temp_low }}°</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// import IconLightRain from '../assets/LightRain.vue'

defineProps({
  temp_low: { type: Number, default: 7 },
  temp_high: { type: Number, default: 14 },
  overview: { type: String, default: 'Light Rain' },
  precipitation: { type: String, default: '5mm - 12mm' },
  // high: { type: Number, default: 17 },
  // low: { type: Number, default: 3 },
})
</script>

<style scoped>
.icon{
  height: 200px;
}

.widget {
  --widget-border: #E5E9EC;
  --widget-text: #262626;

  width: 98%;
  min-height: 60vh;
  box-sizing: border-box;

  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 48px 56px;
  background: #fff;
  border: 1px solid var(--widget-border);
  border-radius: 30px;
  color: var(--widget-text);
}

.summary {
  display: flex;
  align-items: center;
  gap: 48px;
  flex: 0 0 auto;
}

.iconWrap {
  display: flex;
  align-items: center;
  justify-content: center;
}

.iconWrap :deep(svg) {
  width: 230px;
  height: auto;
  display: block;
}

.main {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-width: 180px;
}

.temp {
  margin: 0;
  font-size: 80px;
  line-height: 0.92;
  font-weight: 800;
  letter-spacing: -2px;
  white-space: nowrap;
}

.overview {
  margin-top: 16px;
  font-size: 30px;
  font-weight: 700;
  text-align: center;
  white-space: nowrap;
}

.stats {
  display: flex;
  flex-direction: column;
  gap: 22px;
  margin-left: 20px;
}

.line {
  display: flex;
  align-items: baseline;
  gap: 14px;
  font-size: 24px;
  line-height: 1.35;
  white-space: nowrap;
}

.k {
  font-weight: 700;
}

.v {
  font-weight: 600;
}

@media (max-width: 1100px) {
  .widget {
    padding: 36px;
  }

  .summary {
    gap: 32px;
  }

  .iconWrap :deep(svg) {
    width: 180px;
  }

  .temp {
    font-size: 100px;
  }

  .overview {
    font-size: 24px;
  }

  .stats {
    min-width: 260px;
    gap: 18px;
  }

  .line {
    font-size: 20px;
  }
}

@media (max-width: 850px) {
  .widget {
    flex-direction: column;
    align-items: flex-start;
    gap: 28px;
    min-height: auto;
    padding: 28px;
  }

  .summary {
    width: 100%;
  }

  .stats {
    margin-left: 0;
    min-width: 0;
  }

  .main {
    align-items: flex-start;
  }

  .overview,
  .temp,
  .line {
    white-space: normal;
    text-align: left;
  }
}
</style>