<script setup lang="ts">
import WeatherWidget from '../components/WeatherWidget.vue'
import FilterArea from '@/components/FilterArea.vue'
import { fetchWeather, type AggregatePrediction, type Prediction } from '@/services/weatherApi'
import { ref, computed } from 'vue'

const weatherData = ref<AggregatePrediction | null>(null);
const isLoading = ref(false);
const error = ref<string | null>(null);

// Tab state: 'overview' | 'daily'
const activeTab = ref<'overview' | 'daily'>('overview');

// Pagination state
const currentPage = ref(0);
const DAYS_PER_PAGE = 5;

const totalPages = computed(() => {
  if (!weatherData.value) return 0;
  return Math.ceil(weatherData.value.daily_predictions.length / DAYS_PER_PAGE);
});

const paginatedDays = computed<Prediction[]>(() => {
  if (!weatherData.value) return [];
  const start = currentPage.value * DAYS_PER_PAGE;
  return weatherData.value.daily_predictions.slice(start, start + DAYS_PER_PAGE);
});

function prevPage() {
  if (currentPage.value > 0) currentPage.value--;
}

function nextPage() {
  if (currentPage.value < totalPages.value - 1) currentPage.value++;
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr);
  return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
}

async function handleSearch(payload: { lat: number; lon: number; start: string; end: string }) {
  isLoading.value = true;
  error.value = null;
  weatherData.value = null;
  activeTab.value = 'overview';
  currentPage.value = 0;

  try {
    weatherData.value = await fetchWeather(payload.lat, payload.lon, payload.start, payload.end);
    console.log(weatherData.value);
  } catch (e) {
    error.value = 'Failed to fetch weather prediction. Please try again.';
    console.error(e);
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <main class="page">
    <FilterArea class="filter" :show_limits="false" button_text="Predict Weather" @search="handleSearch"/>

    <div class="main_content">
      <h1 class="title">ML Predictions</h1>

      <section class="content">

        <div v-if="isLoading" class="default_div centered">
          <div class="spinner-wrap">
            <div class="spinner">
              <div class="spinner-ring"></div>
              <div class="spinner-ring spinner-ring--2"></div>
              <div class="spinner-ring spinner-ring--3"></div>
            </div>
          </div>
          <h2 class="default_msg">Loading prediction...</h2>
        </div>

        <div v-else-if="error" class="default_div centered">
          <h2 class="default_msg error-text">{{ error }}</h2>
        </div>

        <div v-else-if="weatherData" class="widget-wrap">

          <div class="tabs">
            <button
              class="tab-btn"
              :class="{ active: activeTab === 'overview' }"
              @click="activeTab = 'overview'"
            >
              Overview
            </button>
            <button
              class="tab-btn"
              :class="{ active: activeTab === 'daily' }"
              @click="activeTab = 'daily'"
            >
              Daily Forecast
            </button>
          </div>


          <div v-if="activeTab === 'overview'" class="tab-panel">
            <WeatherWidget
              :temp_low="Math.round(weatherData.pred_min_temp)"
              :temp_high="Math.round(weatherData.pred_max_temp)"
              overview=""
              :precipitation="Math.round(weatherData.range_precip_prob).toString()"
            />
          </div>

          <div v-else class="tab-panel daily-panel">
            <div class="day-cards">
              <div
                v-for="day in paginatedDays"
                :key="day.target_date"
                class="day-card"
              >
                <div class="day-header">
                  <span class="day-date">{{ formatDate(day.target_date) }}</span>
                </div>

                <div class="day-temps">
                  <span class="temp-high">{{ Math.round(day.pred_max_temp) }}°</span>
                  <span class="temp-sep">/</span>
                  <span class="temp-low">{{ Math.round(day.pred_min_temp) }}°</span>
                </div>

                <div class="day-stats">
                  <div class="stat">
                    <span class="stat-label">Avg</span>
                    <span class="stat-val">{{ Math.round(day.pred_temp) }}°C</span>
                  </div>
                  <div class="stat">
                    <span class="stat-label">Rain</span>
                    <span class="stat-val">{{ Math.round(day.pred_rain_prob * 100)/100 }}%</span>
                  </div>
                  <div class="stat">
                    <span class="stat-label">Snow</span>
                    <span class="stat-val">{{ Math.round(day.pred_snow_prob * 100)/100 }}%</span>
                  </div>
                </div>
              </div>
            </div>
            
            <div class="pagination" v-if="totalPages > 1">
              <button class="page-btn" @click="prevPage" :disabled="currentPage === 0">‹ Prev</button>
              <button class="page-btn" @click="nextPage" :disabled="currentPage === totalPages - 1">Next ›</button>
            </div>
          </div>

        </div>

        <!-- Empty State -->
        <div v-else class="default_div centered">
          <h2 class="default_msg">Select a Date Range and Location to Predict Conditions</h2>
        </div>

      </section>
    </div>
  </main>
</template>

<style scoped>


.page {
  min-height: 100vh;
  background: #f5f5f5;
  display: grid;
  grid-template-columns: 20% 1fr;
  padding: 28px 34px;
  box-sizing: border-box;
}

.main_content {
  margin-left: 2rem;
}

.title {
  margin: 0 0 18px 0;
  font-size: 26px;
  font-weight: 800;
  color: #262626;
}

.content {
  width: 100%;
}

.widget-wrap {
  width: 100%;
}

.default_div {
  width: 100%;
}

.default_div.centered {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 280px;
  gap: 16px;
}

.default_msg {
  margin: 0;
  font-size: 1.1rem;
  color: #262626;
  text-align: center;
}

.empty-icon,
.error-icon {
  font-size: 3rem;
  line-height: 1;
}

.error-text {
  color: #c0392b;
}

.spinner-wrap {
  position: relative;
  width: 64px;
  height: 64px;
}

.spinner {
  width: 64px;
  height: 64px;
  position: relative;
}

.spinner-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 3px solid transparent;
  border-top-color: #3EA4F9;
  animation: spin 1s linear infinite;
}

.spinner-ring--2 {
  inset: 8px;
  border-top-color: #5587F3;
  animation-duration: 1.4s;
  animation-direction: reverse;
}

.spinner-ring--3 {
  inset: 16px;
  border-top-color: #7065ED;
  animation-duration: 1.8s;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.tabs {
  display: flex;
  gap: 4px;
  border-bottom: 2px solid #e0e0e0;
  margin-bottom: 20px;
}

.tab-btn {
  padding: 8px 20px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #777;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  margin-bottom: -2px;
  cursor: pointer;
  transition: color 0.15s, border-color 0.15s;
  display: flex;
  align-items: center;
  gap: 8px;
}

.tab-btn:hover {
  color: #3EA4F9;
}

.tab-btn.active {
  color: #3EA4F9;
  border-bottom-color: #3EA4F9;
}

/* .tab-panel {
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(4px); }
  to   { opacity: 1; transform: translateY(0); }
} */


.daily-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.day-cards {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.day-card {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 14px 18px;
  display: grid;
  grid-template-columns: auto 1fr auto;
  grid-template-rows: auto auto;
  column-gap: 16px;
  row-gap: 8px;
  align-items: center;
  transition: box-shadow 0.15s;
}

.day-header {
  grid-column: 1;
  grid-row: 1;
  display: flex;
  align-items: center;
  gap: 8px;
}

.day-icon {
  font-size: 1.5rem;
  line-height: 1;
}

.day-date {
  font-weight: 700;
  font-size: 0.95rem;
  color: #262626;
  white-space: nowrap;
}

.day-temps {
  grid-column: 2;
  grid-row: 1;
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.temp-high {
  font-size: 1.25rem;
  font-weight: 800;
  color: #7065ED;
}

.temp-sep {
  color: #9ca3af;
  font-size: 1rem;
}

.temp-low {
  font-size: 1.1rem;
  font-weight: 600;
  color: #3EA4F9;
}

.day-stats {
  grid-column: 3;
  grid-row: 1;
  display: flex;
  gap: 14px;
}

.stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.stat-label {
  font-size: 0.7rem;
  font-weight: 600;
  /* text-transform: uppercase; */
  letter-spacing: 0.05em;
  color: #9ca3af;
}

.stat-val {
  font-size: 0.9rem;
  font-weight: 700;
  color: #262626;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 4px;
}

.page-btn {
  padding: 6px 16px;
  font-size: 0.9rem;
  font-weight: 600;
  color: #3EA4F9;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 8px;
  cursor: pointer;
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

@media (max-width: 1000px) {
  .day-card {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto auto auto;
  }

  .day-header { grid-column: 1; grid-row: 1; }
  .day-temps  { grid-column: 2; grid-row: 1; justify-content: flex-end; }
  .day-stats  { grid-column: 1 / -1; grid-row: 2; justify-content: flex-start; }
  .precip-bar-wrap { grid-row: 3; }
}

@media (max-width: 640px) {
  .page {
    grid-template-columns: 1fr;
    padding: 16px;
  }

  .main_content {
    margin-left: 0;
    margin-top: 1rem;
  }
}
</style>
