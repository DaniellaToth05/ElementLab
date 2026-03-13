import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import WeatherVisualizationView from '../views/WeatherVisualizationView.vue'
import DataTableView from '@/views/DataTableView.vue'
// import WeatherVisualizationView from '../views/WeatherVisualizationView.vue'
import WeatherPredictionsView from '../views/WeatherPredictionsView.vue'
// import DataTableView from '../views/DataTableView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path:'/visualization',
      name: 'Visualization',
      component: WeatherVisualizationView,
    },
    {
      path:'/historical',
      name: 'Historical',
      component: DataTableView,
    },
    {
      path:'/ml',
      name: 'ML',
      component: WeatherPredictionsView,
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('../views/AboutView.vue'),
    },
  ],
})

export default router
