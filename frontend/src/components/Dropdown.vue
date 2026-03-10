<template>
    <div class="dropdown-container" ref="dropdownRef">
  
      <!-- main dropdown button -->
      <button class="dropdown-button" type="button" @click="toggleDropdown">
  
        <div class="dropdown-left">
  
          <!-- show icon if we want one -->
          <span v-if="icon" class="dropdown-icon">
            {{ icon }}
          </span>
  
          <!-- show selected option if one exists -->
          <span v-if="selectedOption" class="dropdown-text">
            {{ selectedOption.label }}
          </span>
  
          <!-- otherwise show placeholder -->
          <span v-else class="dropdown-text placeholder">
            {{ placeholder }}
          </span>
  
        </div>
  
        <!-- arrow icon -->
        <span class="dropdown-arrow" :class="{ open: isOpen }">⌄</span>
  
      </button>
  
  
      <!-- dropdown menu options -->
      <ul v-if="isOpen" class="dropdown-menu">
  
        <li
          v-for="option in options"
          :key="option.value"
          class="dropdown-item"
          @click="selectOption(option)"
        >
          {{ option.label }}
        </li>
  
      </ul>
  
    </div>
  </template>
  
  <script>
  export default {
    name: "Dropdown",
  
    props: {
  
      // array of dropdown options
      // ex:
      // [{ label: "Toronto", value: "toronto" }]
      options: {
        type: Array,
        required: true
      },
  
      // placeholder text before selection
      placeholder: {
        type: String,
        default: "Select Option"
      },
  
      modelValue: {
        type: [String, Number],
        default: ""
      },
  
      // optional icon
      icon: {
        type: String,
        default: ""
      }
  
    },
  
    data() {
      return {
  
        // controls whether dropdown is open
        isOpen: false
  
      };
    },
  
    computed: {
  
      // find the currently selected option
      selectedOption() {
  
        for (let option of this.options) {
  
          if (option.value === this.modelValue) {
            return option;
          }
  
        }
  
        return null;
      }
  
    },
  
    methods: {
  
      // toggle dropdown open/closed
      toggleDropdown() {
        this.isOpen = !this.isOpen;
      },
  
      // when an option is selected
      selectOption(option) {
  
        // send value to parent component
        this.$emit("update:modelValue", option.value);
  
        // close dropdown
        this.isOpen = false;
  
      },
  
      // close dropdown if user clicks outside
      handleClickOutside(event) {
  
        if (
          this.$refs.dropdownRef &&
          !this.$refs.dropdownRef.contains(event.target)
        ) {
          this.isOpen = false;
        }
  
      }
  
    },
  
    mounted() {
  
      // detect clicks outside component
      document.addEventListener("click", this.handleClickOutside);
  
    },
  
    beforeUnmount() {
  
      // remove listener when component is destroyed
      document.removeEventListener("click", this.handleClickOutside);
  
    }
  
  };
  </script>
  
  <style scoped>
  
  /* dropdown wrapper */
  .dropdown-container {
    position: relative;
    width: 180px;
    font-family: Arial, sans-serif;
  }
  
  /* button style */
  .dropdown-button {
    width: 100%;
    height: 40px;
    background-color: #EBEBEB;
    border: 1px solid #E5E9EC;
    border-radius: 6px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    color: #262626;
  }
  
  /* left side content */
  .dropdown-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  
  /* icon styling */
  .dropdown-icon {
    font-size: 14px;
  }
  
  /* dropdown text */
  .dropdown-text {
    font-size: 14px;
    color: #262626;
  }
  
  /* placeholder style */
  .placeholder {
    color: #777;
  }
  
  /* arrow icon */
  .dropdown-arrow {
    font-size: 14px;
    transition: transform 0.2s ease;
  }
  
  /* rotate arrow when open */
  .dropdown-arrow.open {
    transform: rotate(180deg);
  }
  
  /* dropdown menu */
  .dropdown-menu {
    position: absolute;
    top: 46px;
    left: 0;
    width: 100%;
    background: white;
    border: 1px solid #E5E9EC;
    border-radius: 6px;
    list-style: none;
    padding: 6px 0;
    margin: 0;
    box-shadow: 0 4px 10px rgba(0,0,0,0.08);
  }
  
  /* dropdown item */
  .dropdown-item {
    padding: 10px 12px;
    cursor: pointer;
    color: #262626;
  }
  
  /* hover effect */
  .dropdown-item:hover {
    background-color: #EBEBEB;
  }
  
  </style>