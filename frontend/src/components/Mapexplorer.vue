<template>
  <div class="map-explorer">

    <!-- Search Bar -->
    <div class="search-bar">
      <div class="search-controls">
        <div class="search-input-wrap">
          <input
            v-model="searchQuery"
            class="search-input"
            type="text"
            placeholder="Search a place in Ontario…"
            @input="onInput"
            @keydown.enter="searchPlace"
            @keydown.escape="suggestions = []"
            @blur="onBlur"
            @focus="onFocus"
          />

          <!-- Suggestions -->
          <ul v-if="suggestions.length && showSuggestions" class="suggestions">
            <li
              v-for="(s, i) in suggestions"
              :key="i"
              class="suggestion-item"
              @mousedown.prevent="selectSuggestion(s)"
            >
              {{ s.display_name }}
            </li>
          </ul>
        </div>

        <DateSelect class="date-select" v-model="selectedDate" :isRange="false" />
      </div>

      <p v-if="noResults" class="no-results">
        No locations found in Ontario for "{{ lastQuery }}"
      </p>
    </div>

    <!-- Map -->
    <div class="map-wrap">
      <div ref="mapEl" class="map"></div>

      <div class="legend map-legend" aria-label="Temperature color scale">
        <div class="legend-title">Temperature Scale (C)</div>
        <div class="legend-gradient"></div>
        <div class="legend-labels">
          <span>{{ TEMP_MIN }}C</span>
          <span>{{ TEMP_MAX }}C</span>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import DateSelect from './DateSelect.vue';

type NominatimResult = {
  display_name: string;
  lat: string;
  lon: string;
};

type MapInstance = {
  flyTo: (latLng: [number, number], zoom: number) => void;
  remove: () => void;
  removeLayer: (layer: any) => void;
};

type MarkerInstance = {
  setLatLng: (latLng: [number, number]) => void;
  bindPopup: (content: string) => { openPopup: () => void };
};

type CircleResult = {
  latitude_y: number;
  longitude_x: number;
  station_name: string;
  mean_temp_c: number;
  total_precip_mm: number;
}

defineOptions({
  name: 'MapExplorer',
});

const mapEl = ref<HTMLDivElement | null>(null);
const map = ref<MapInstance | null>(null);
const marker = ref<MarkerInstance | null>(null);
const searchQuery = ref<string>('');
const suggestions = ref<NominatimResult[]>([]);
const showSuggestions = ref<boolean>(false);
const noResults = ref<boolean>(false);
const lastQuery = ref<string>('');
const debounceTimer = ref<ReturnType<typeof setTimeout> | null>(null);
const selectedDate = ref<Date | null>(null);
const circleReferences: any[] = [];
var circleResponse: CircleResult[] = [];

var ready = false;
const TEMP_MIN = -10;
const TEMP_MAX = 20;

function loadLeaflet() {
  return new Promise<void>(resolve => {
    if (window.L) return resolve();
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
    document.head.appendChild(link);
    const script = document.createElement('script');
    script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
    script.onload = () => resolve();
    document.head.appendChild(script);
  });
}

function onInput() {
  noResults.value = false;
  if (debounceTimer.value !== null) clearTimeout(debounceTimer.value);
  if (!searchQuery.value.trim()) {
    suggestions.value = [];
    return;
  }
  debounceTimer.value = setTimeout(() => fetchSuggestions(), 300);
}

async function fetchSuggestions() {
  const res = await fetch(
    `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(searchQuery.value + ', Ontario, Canada')}&countrycodes=ca&limit=5`
  );
  const data = (await res.json()) as NominatimResult[];
  suggestions.value = data.filter(r => r.display_name.includes('Ontario'));
  showSuggestions.value = true;
}

async function searchPlace() {
  const q = searchQuery.value.trim();
  if (!q) return;
  lastQuery.value = q;
  suggestions.value = [];
  const res = await fetch(
    `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(q + ', Ontario, Canada')}&countrycodes=ca&limit=1`
  );
  const data = (await res.json()) as NominatimResult[];
  const result = data.find(r => r.display_name.includes('Ontario'));
  if (result) {
    flyTo(result);
    noResults.value = false;
  } else {
    noResults.value = true;
  }
}

function selectSuggestion(s: NominatimResult) {
  searchQuery.value = s.display_name.split(',')[0] ?? '';
  suggestions.value = [];
  flyTo(s);
}

function flyTo(place: NominatimResult) {
  const lat = parseFloat(place.lat);
  const lng = parseFloat(place.lon);
  if (!map.value || !marker.value) return;
  map.value.flyTo([lat, lng], 13);
  marker.value.setLatLng([lat, lng]);
  marker.value.bindPopup(place.display_name.split(',').slice(0, 2).join(',')).openPopup();
}

function onFocus() {
  showSuggestions.value = true;
}

function onBlur() {
  setTimeout(() => {
    showSuggestions.value = false;
  }, 150);
}

function temperatureToColor(tempC: number): string {
  const clamped = Math.min(TEMP_MAX, Math.max(TEMP_MIN, tempC));
  const t = (clamped - TEMP_MIN) / (TEMP_MAX - TEMP_MIN);

  // Hue 220 ~= deep blue for cold, hue 0 ~= deep red for hot.
  const hue = Math.round(220 * (1 - t));
  return `hsl(${hue}, 85%, 38%)`;
}

watch(selectedDate, () => {
  updateCircles();
});

async function updateCircles() {
  const thisDate = selectedDate.value

  if (thisDate !== undefined && thisDate instanceof Date) {
    const response = await fetch(`http://127.0.0.1:8000/map-data/?date=${thisDate.toISOString().split('T')[0]}`);
    circleResponse = (await response.json())

    console.log(circleResponse)

    for (const item of circleReferences) {
      map.value?.removeLayer(item);
    }

    const L = window.L;
    for (const item of circleResponse) {
      const newCircle = L.circle([item.latitude_y, item.longitude_x], {
        color: temperatureToColor(item.mean_temp_c),
        fillColor: temperatureToColor(item.mean_temp_c),
        fillOpacity: 0.5,
        radius: 5000
      }).bindPopup(`<b>${item.station_name}</b><br>Lat: ${item.latitude_y}, Lon: ${item.longitude_x}<br>Temp: ${item.mean_temp_c}C`).addTo(map.value);

      circleReferences.push(newCircle);
    }

    ready = true;
  }
}

onMounted(() => {
  loadLeaflet().then(() => {
    const L = window.L;
    if (!mapEl.value) return;
    map.value = L.map(mapEl.value).setView([43.5448, -80.2482], 13);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map.value);
    marker.value = L.marker([43.5448, -80.2482]).addTo(map.value);
    marker.value?.bindPopup('Guelph, Ontario').openPopup();
  });
});

onBeforeUnmount(() => {
  if (debounceTimer.value !== null) clearTimeout(debounceTimer.value);
  if (map.value) map.value.remove();
});
</script>

<style scoped>
.map-explorer {
  display: flex;
  flex-direction: column;
  height: 100vh;
  font-family: sans-serif;
}

.search-bar {
  position: relative;
  z-index: 1000;
  padding: 10px;
  background: #fff;
  border-bottom: 1px solid #ddd;
}

.search-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.legend {
  padding: 8px 10px;
  border: 1px solid #e5e9ec;
  border-radius: 8px;
  background: rgba(250, 251, 252, 0.95);
  width: 220px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
}

.legend-title {
  margin-bottom: 6px;
  font-size: 12px;
  font-weight: 600;
  color: #1f2937;
}

.legend-gradient {
  height: 12px;
  border-radius: 999px;
  border: 1px solid #d8dde4;
  background: linear-gradient(
    90deg,
    hsl(220, 85%, 38%) 0%,
    hsl(147, 85%, 38%) 33%,
    hsl(73, 85%, 42%) 66%,
    hsl(0, 85%, 38%) 100%
  );
}

.legend-labels {
  margin-top: 4px;
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #4b5563;
}

.search-input-wrap {
  position: relative;
  flex: 1;
}

.search-input {
  width: 100%;
  padding: 8px 12px;
  font-size: 14px;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-sizing: border-box;
}

.date-select {
  width: 260px;
  flex: 0 0 260px;
}

.suggestions {
  position: absolute;
  top: 100%;
  margin: 4px 40px 0;
  padding: 0;
  list-style: none;
  background: #fff;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  max-height: 240px;
  overflow-y: auto;
}

.suggestion-item {
  padding: 9px 12px;
  font-size: 13px;
  border-bottom: 1px solid #eee;
  cursor: pointer;
}

.suggestion-item:hover {
  background: #f5f5f5;
}

.no-results {
  margin: 6px 0 0;
  font-size: 13px;
  color: #999;
}

.map-wrap {
  position: relative;
  flex: 1;
}

.map {
  height: 100%;
}

.map-legend {
  position: absolute;
  right: 16px;
  bottom: 90px;
  z-index: 500;
}

@media (max-width: 900px) {
  .search-controls {
    flex-direction: column;
    align-items: stretch;
  }

  .date-select {
    width: 100%;
    flex: 1 1 auto;
  }

  .map-legend {
    right: 10px;
    bottom: 10px;
    width: 200px;
  }
}
</style>