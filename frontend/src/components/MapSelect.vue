<template>
  <div class="location-picker">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />

    <!-- Input trigger (inputMode only) -->
    <template v-if="props.inputMode">
      <div class="location-input" @click="open = true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z" />
          <circle cx="12" cy="9" r="2.5" />
        </svg>
        <span :class="selectedName ? 'has-value' : 'placeholder'">{{ selectedName ?? 'Select a location…' }}</span>
        <svg v-if="selectedName" class="clear-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="2.5" @click.stop="clearSelection">
          <line x1="18" y1="6" x2="6" y2="18" />
          <line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </div>
      <div v-if="open" class="backdrop" @click="open = false" />
    </template>

    <!-- Map UI -->
    <transition name="picker-dropdown">
      <div v-if="!props.inputMode || open" class="map-ui" :class="{ floating: props.inputMode }">
        <div class="search-bar" :class="{ focused: searchFocused }">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input ref="searchInput" v-model="searchQuery" type="text" placeholder="Search for a location…"
            autocomplete="off" @focus="searchFocused = true" @blur="handleBlur" @input="onSearchInput"
            @keydown.enter="searchLocations" @keydown.escape="clearSearch" />
          <button v-if="searchQuery" class="clear-btn" @mousedown.prevent="clearSearch">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
          <div v-if="isSearching" class="spinner" />
        </div>

        <transition name="dropdown">
          <ul v-if="searchResults.length && showResults" class="search-results">
            <li v-for="r in searchResults" :key="r.properties.osm_id" @mousedown.prevent="selectResult(r)">
              <span class="result-name">{{ r.properties.name }}</span>
              <span class="result-sub">{{ [r.properties.city, r.properties.state,
              r.properties.country].filter(Boolean).join(', ') }}</span>
            </li>
          </ul>
        </transition>

        <div ref="mapContainer" class="map" />
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'

declare global { interface Window { L: any } }

interface PhotonFeature {
  type: 'Feature'
  geometry: { type: 'Point'; coordinates: [number, number] }
  properties: { osm_id: number; name: string; city?: string; state?: string; country?: string; countrycode?: string }
}

export interface SelectedLocation { lat: number; lng: number; name: string }

const props = defineProps<{ inputMode?: boolean }>()
const emit = defineEmits<{ 'location-selected': [location: SelectedLocation] }>()

const mapContainer = ref<HTMLElement | null>(null)
const searchInput = ref<HTMLInputElement | null>(null)
const map = ref<any>(null)
const marker = ref<any>(null)
const searchQuery = ref('')
const searchResults = ref<PhotonFeature[]>([])
const showResults = ref(false)
const searchFocused = ref(false)
const isSearching = ref(false)
const open = ref(false)
const selectedName = ref<string | null>(null)
let debounce: ReturnType<typeof setTimeout> | null = null

async function initMap() {
  if (!window.L) await new Promise<void>(resolve => {
    const s = Object.assign(document.createElement('script'), { src: 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js', onload: resolve })
    document.head.appendChild(s)
  })
  if (!mapContainer.value) return
  map.value = window.L.map(mapContainer.value, { center: [43.5448, -80.2482], zoom: 12, zoomControl: true, attributionControl: false })
  window.L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19 }).addTo(map.value)
  window.L.control.attribution({ prefix: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map.value)
  map.value.on('click', (e: any) => placeMarker(e.latlng.lat, e.latlng.lng, `${e.latlng.lat.toFixed(4)}, ${e.latlng.lng.toFixed(4)}`))
}


onMounted(() => { if (!props.inputMode) initMap() })
onBeforeUnmount(() => map.value?.remove())

watch(open, (val) => {
  if (val) {
    setTimeout(initMap, 50)
  } else {
    map.value?.remove()
    map.value = null
    marker.value = null
  }
})

function placeMarker(lat: number, lng: number, name: string) {
  marker.value?.remove()
  const icon = window.L.divIcon({
    className: '',
    html: `<div class="lp-marker"><div class="lp-dot"></div><div class="lp-ring"></div></div>`,
    iconSize: [28, 28], iconAnchor: [14, 14],
  })
  marker.value = window.L.marker([lat, lng], { icon }).addTo(map.value)
  selectedName.value = name
  emit('location-selected', { lat, lng, name })
}

function onSearchInput() {
  if (debounce) clearTimeout(debounce)
  if (!searchQuery.value.trim()) { searchResults.value = []; showResults.value = false; return }
  debounce = setTimeout(searchLocations, 400)
}

async function searchLocations() {
  if (searchQuery.value.trim().length < 2) return
  isSearching.value = true
  showResults.value = true
  try {
    const data = await fetch(
      `https://photon.komoot.io/api/?q=${encodeURIComponent(searchQuery.value)}&limit=5&lang=en&bbox=-141.0,41.7,-52.6,83.1`,
      { headers: { 'Accept-Language': 'en' } }
    ).then(r => r.json())
    const features: PhotonFeature[] = data.features ?? []
    searchResults.value = [...features.filter(f => f.properties.countrycode === 'CA'), ...features.filter(f => f.properties.countrycode !== 'CA')]
  } catch { searchResults.value = [] }
  finally { isSearching.value = false }
}

function selectResult(r: PhotonFeature) {
  const [lng, lat] = r.geometry.coordinates
  map.value?.setView([lat, lng], 13, { animate: true })
  placeMarker(lat, lng, r.properties.name)
  searchQuery.value = r.properties.name
  showResults.value = false
  searchResults.value = []
  if (props.inputMode) open.value = false
}

function clearSelection() { selectedName.value = null; marker.value?.remove(); marker.value = null }
function handleBlur() { searchFocused.value = false; setTimeout(() => { showResults.value = false }, 150) }
function clearSearch() { searchQuery.value = ''; searchResults.value = []; showResults.value = false; searchInput.value?.focus() }
</script>

<style scoped>
.location-picker {
  position: relative;
  display: flex;
  flex-direction: column;
  width: 100%;
  font-family: inherit;
}

/* Input trigger */
.location-input {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font-size: 0.875rem;
  transition: border-color 0.15s, box-shadow 0.15s;
  user-select: none;
}

.location-input:hover {
  border-color: #6366f1;
}

.location-input svg {
  width: 16px;
  height: 16px;
  color: #9ca3af;
  flex-shrink: 0;
}

.location-input .placeholder {
  color: #9ca3af;
  flex: 1;
}

.location-input .has-value {
  color: #111827;
  flex: 1;
}

.location-input .clear-icon {
  color: #9ca3af;
  transition: color 0.15s;
}

.location-input .clear-icon:hover {
  color: #374151;
}

/* Floating map panel (inputMode) */
.map-ui.floating {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: #fff;
  border-radius: 6px;
  overflow: hidden;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  z-index: 1000;
}

.backdrop {
  position: fixed;
  inset: 0;
  z-index: 999;
}

/* Search bar */
.search-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-bottom: none;
  border-radius: 6px 6px 0 0;
  background: #fff;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.map-ui.floating .search-bar {
  border-radius: 0;
  border-left: none;
  border-right: none;
  border-top: none;
  border-bottom: 1px solid #d1d5db;
}

.search-bar.focused {
  border-color: #6366f1;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.15);
}

.search-bar svg {
  width: 16px;
  height: 16px;
  color: #9ca3af;
  flex-shrink: 0;
}

.search-bar input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 0.875rem;
  color: #111827;
  background: transparent;
}

.search-bar input::placeholder {
  color: #9ca3af;
}

.clear-btn {
  display: flex;
  background: none;
  border: none;
  cursor: pointer;
  color: #9ca3af;
  padding: 2px;
  transition: color 0.15s;
}

.clear-btn:hover {
  color: #374151;
}

.clear-btn svg {
  width: 14px;
  height: 14px;
}

.spinner {
  width: 14px;
  height: 14px;
  border: 2px solid #e5e7eb;
  border-top-color: #6366f1;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.search-results {
  position: absolute;
  top: 41px;
  left: 0;
  right: 0;
  background: #fff;
  border: 1px solid #d1d5db;
  border-top: none;
  list-style: none;
  margin: 0;
  padding: 0;
  z-index: 2000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.search-results li {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.1s;
}

.search-results li:hover {
  background: #f3f4f6;
}

.search-results li+li {
  border-top: 1px solid #f3f4f6;
}

.result-name {
  font-size: 0.85rem;
  color: #111827;
  font-weight: 500;
}

.result-sub {
  font-size: 0.75rem;
  color: #6b7280;
}

.map {
  width: 100%;
  height: 320px;
  border: 1px solid #d1d5db;
  border-radius: 0 0 6px 6px;
}

.map-ui.floating .map {
  border-radius: 0;
  border: none;
}

:global(.lp-marker) {
  position: relative;
  width: 28px;
  height: 28px;
}

:global(.lp-dot) {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 10px;
  height: 10px;
  background: #6366f1;
  border: 2px solid #fff;
  border-radius: 50%;
  box-shadow: 0 1px 6px rgba(99, 102, 241, 0.5);
  z-index: 2;
}

:global(.lp-ring) {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 26px;
  height: 26px;
  border: 2px solid rgba(99, 102, 241, 0.35);
  border-radius: 50%;
  animation: lp-pulse 1.6s ease-out infinite;
}

@keyframes lp-pulse {
  0% {
    transform: translate(-50%, -50%) scale(0.5);
    opacity: 1;
  }

  100% {
    transform: translate(-50%, -50%) scale(1.8);
    opacity: 0;
  }
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.12s, transform 0.12s;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

.picker-dropdown-enter-active,
.picker-dropdown-leave-active {
  transition: opacity 0.15s, transform 0.15s;
}

.picker-dropdown-enter-from,
.picker-dropdown-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>