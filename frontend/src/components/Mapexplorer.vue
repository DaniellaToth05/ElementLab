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

        <DateSelect class="date-select" />
      </div>

      <p v-if="noResults" class="no-results">
        No locations found in Ontario for "{{ lastQuery }}"
      </p>
    </div>

    <!-- Map -->
    <div ref="mapEl" class="map"></div>

  </div>
</template>

<script>
import DateSelect from './DateSelect.vue';

export default {
  name: 'MapExplorer',
  components: {
    DateSelect,
  },

  data() {
    return {
      map: null,
      marker: null,
      searchQuery: '',
      suggestions: [],
      showSuggestions: false,
      noResults: false,
      lastQuery: '',
      debounceTimer: null,
    };
  },

  mounted() {
    this.loadLeaflet().then(() => {
      const L = window.L;
      this.map = L.map(this.$refs.mapEl).setView([43.5448, -80.2482], 13);
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(this.map);
      this.marker = L.marker([43.5448, -80.2482]).addTo(this.map);
      this.marker.bindPopup('Guelph, Ontario').openPopup();
      this.getCircles()
    });
  },

  beforeUnmount() {
    if (this.map) this.map.remove();
  },

  methods: {
    loadLeaflet() {
      return new Promise(resolve => {
        if (window.L) return resolve();
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
        document.head.appendChild(link);
        const script = document.createElement('script');
        script.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
        script.onload = resolve;
        document.head.appendChild(script);
      });
    },

    onInput() {
      this.noResults = false;
      clearTimeout(this.debounceTimer);
      if (!this.searchQuery.trim()) { this.suggestions = []; return; }
      this.debounceTimer = setTimeout(() => this.fetchSuggestions(), 300);
    },

    async fetchSuggestions() {
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(this.searchQuery + ', Ontario, Canada')}&countrycodes=ca&limit=5`
      );
      const data = await res.json();
      this.suggestions = data.filter(r => r.display_name.includes('Ontario'));
      this.showSuggestions = true;
    },

    async searchPlace() {
      const q = this.searchQuery.trim();
      if (!q) return;
      this.lastQuery = q;
      this.suggestions = [];
      const res = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(q + ', Ontario, Canada')}&countrycodes=ca&limit=1`
      );
      const data = await res.json();
      const result = data.find(r => r.display_name.includes('Ontario'));
      if (result) {
        this.flyTo(result);
        this.noResults = false;
      } else {
        this.noResults = true;
      }
    },

    selectSuggestion(s) {
      this.searchQuery = s.display_name.split(',')[0];
      this.suggestions = [];
      this.flyTo(s);
    },

    flyTo(place) {
      const lat = parseFloat(place.lat);
      const lng = parseFloat(place.lon);
      this.map.flyTo([lat, lng], 13);
      this.marker.setLatLng([lat, lng]);
      this.marker.bindPopup(place.display_name.split(',').slice(0, 2).join(',')).openPopup();
    },

    onFocus() { this.showSuggestions = true; },
    onBlur()  { setTimeout(() => { this.showSuggestions = false; }, 150); },

    async getCircles() {

      const response = await fetch(`http://127.0.0.1:8000/map-data/?date=2023-01-01`)


      const data = await response.json();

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
        }).bindPopup(`<b>${item.station_name}</b><br>Lat: ${item.latitude_y}, Lon: ${item.longitude_x}`).addTo(this.map);
      }
    }
  },
};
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