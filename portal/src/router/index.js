import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/HomeView.vue'
import SitesList from '../views/SitesList.vue'
import SiteDetail from '../views/SiteDetail.vue'
import MyReviews from '../views/MyReviews.vue'
import MyFavorites from '@/views/MyFavorites.vue'
import NotFound from '@/views/NotFound.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home,
    },
    {
      path: '/my-reviews',
      name: 'my-reviews',
      component: MyReviews,
      beforeEnter: (to, from, next) => {
        const token = localStorage.getItem('token')
        if (!token) next('/')
        else next()
      },
    },
    {
      path: '/my-favorites',
      name: 'my-favorites',
      component: MyFavorites,
      beforeEnter: (to, from, next) => {
        const token = localStorage.getItem('token')
        if (!token) next('/')
        else next()
      },
    },
    {
      path: '/sites',
      name: 'sites',
      component: SitesList,
      meta: { showFilters: true }
    },
    {
      path: '/sites/:id',
      name: 'site-detail',
      component: SiteDetail,
      props: true,
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: NotFound,
    },
  ],
})

export default router
