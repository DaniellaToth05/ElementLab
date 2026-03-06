<!-- Weather Widget for weather predictions -->
<template>
  <div class="widget">
    <!-- icon -->
    <i class="iconWrap" aria-hidden="true">
        <IconWeatherLightRain />
    </i>

    <!-- details -->
    <div class="details">
      <!-- temp + overview (center column) -->
      <div class="main">
        <h3 class="temp">{{ temp }}°</h3>
        <div class="overview">{{ overview }}</div>
      </div>

      <!-- right column -->
      <div class="stats">
        <div class="line">
          <span class="k">Precipitation:</span>
          <span class="v">{{ precipitation }}</span>
        </div>
        <div class="line">
          <span class="k">High:</span>
          <span class="v">{{ high }}°</span>
        </div>
        <div class="line">
          <span class="k">Low:</span>
          <span class="v">{{ low }}°</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import IconWeatherLightRain from './icons/IconWeatherLightRain.vue'

defineProps({
  temp: { type: Number, default: 7 },
  overview: { type: String, default: "Light Rain" },
  precipitation: { type: String, default: "5mm" },
  high: { type: Number, default: 9 },
  low: { type: Number, default: 3 },
});
</script>

<style scoped>
:root {
  --widget-border: #e5e9ec;
  --widget-text: #262626;
}

.widget {
  display: flex;
  position: relative;

  background: #ffffff;
  border: 1px solid var(--widget-border);
  border-radius: 22px;

  padding: 22px 26px;
  color: var(--widget-text);

  width: 100%;
  max-width: 980px;
  box-sizing: border-box;
}

.details {
  flex: 1;
  margin-left: 1rem;
  display: flex;
  align-items: center;
  gap: 34px;
}

i.iconWrap {
  display: flex;
  place-items: center;
  place-content: center;

  width: 200px;
  height: 140px;

  flex: 0 0 auto;
}

.iconWrap svg {
  width: 170px;
  height: auto;
  display: block;
}

/* middle */
.main {
  flex: 0 0 auto;
  min-width: 170px;
  display: grid;
  justify-items: center;
  gap: 10px;
}

/* “heading” equivalent */
h3.temp {
  font-size: 92px;
  font-weight: 800;
  margin: 0;
  line-height: 0.95;
  letter-spacing: -1px;
  color: var(--widget-text);
}

.overview {
  font-size: 22px;
  font-weight: 600;
  color: var(--widget-text);
}

/* right */
.stats {
  margin-left: auto;
  display: grid;
  gap: 12px;
  min-width: 280px;
}

.line {
  display: flex;
  align-items: baseline;
  gap: 10px;
  font-size: 22px;
  color: var(--widget-text);
}

.k {
  font-weight: 700;
}

.v {
  font-weight: 600;
}

@media (max-width: 720px) {
  .widget {
    padding: 18px 18px;
  }

  i.iconWrap {
    width: 150px;
    height: 120px;
  }

  .iconWrap svg {
    width: 140px;
  }

  .details {
    gap: 18px;
    flex-wrap: wrap;
  }

  h3.temp {
    font-size: 72px;
  }

  .overview {
    font-size: 18px;
  }

  .stats {
    min-width: unset;
    width: 100%;
    margin-left: 0;
  }

  .line {
    font-size: 18px;
  }
}
</style>