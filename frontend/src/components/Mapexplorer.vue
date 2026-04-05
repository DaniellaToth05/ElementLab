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
    <div ref="mapEl" class="map"></div>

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
};

type MarkerInstance = {
  setLatLng: (latLng: [number, number]) => void;
  bindPopup: (content: string) => { openPopup: () => void };
};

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

watch(selectedDate, () => {
  getCircles();
});

async function getCircles() {
  const thisDate = selectedDate.value

  if (thisDate !== undefined && thisDate instanceof Date) {
    const response = await fetch(`http://127.0.0.1:8000/map-data/?date=${thisDate.toISOString().split('T')[0]}`);
    const data = (await response.json()) as Array<{
      latitude_y: number;
      longitude_x: number;
      station_name: string;
    }>;

    console.log(data)

    if (!Array.isArray(data)) {
      console.error("Expected array, got:", data);
      return;
    }

    const L = window.L;
    for (const item of data) {
      L.circle([item.latitude_y, item.longitude_x], {
        color: 'red',
        fillColor: '#f03',
        fillOpacity: 0.5,
        radius: 5000
      }).bindPopup(`<b>${item.station_name}</b><br>Lat: ${item.latitude_y}, Lon: ${item.longitude_x}`).addTo(map.value);
    } 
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
    getCircles();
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

.map {
  flex: 1;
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
}
</style>