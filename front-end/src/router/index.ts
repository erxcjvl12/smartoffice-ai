import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/auth/Login.vue'),
    meta: { layout: 'auth' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/auth/Register.vue'),
    meta: { layout: 'auth' },
  },
  {
    // /forgot-password 已废弃：简化版不再支持基于邮箱的密码重置
    path: '/forgot-password',
    redirect: { name: 'login' },
  },
  {
    path: '/',
    component: () => import('../layouts/DefaultLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: { name: 'chat' } },
      { path: 'chat', name: 'chat', component: () => import('../views/chat/Conversation.vue') },
      { path: 'chat/empty', name: 'chat-empty', component: () => import('../views/chat/Empty.vue') },
      { path: 'voice', name: 'voice', component: () => import('../views/voice/VoiceInput.vue') },
      { path: 'image/painting', name: 'image-painting', component: () => import('../views/image/Painting.vue') },
      { path: 'image/gallery', name: 'image-gallery', component: () => import('../views/image/Gallery.vue') },
      { path: 'documents', name: 'document-library', component: () => import('../views/document/Library.vue') },
      { path: 'documents/upload', name: 'document-upload', component: () => import('../views/document/Upload.vue') },
      { path: 'documents/:id', name: 'document-detail', component: () => import('../views/document/Detail.vue') },
      { path: 'documents/:id/qa', name: 'document-qa', component: () => import('../views/document/QA.vue') },
      { path: 'search', name: 'search', component: () => import('../views/search/Results.vue') },
    ],
  },
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requiresAuth: true, layout: 'admin' },
    children: [
      { path: '', redirect: { name: 'admin-models' } },
      { path: 'models', name: 'admin-models', component: () => import('../views/admin/Models.vue') },
      { path: 'models/add', name: 'admin-models-add', component: () => import('../views/admin/AddModel.vue') },
      { path: 'usage', name: 'admin-usage', component: () => import('../views/admin/Usage.vue') },
    ],
  },
  {
    path: '/settings',
    component: () => import('../views/settings/Layout.vue'),
    meta: { requiresAuth: true, layout: 'settings' },
    children: [
      { path: '', redirect: { name: 'settings-profile' } },
      { path: 'profile', name: 'settings-profile', component: () => import('../views/settings/Profile.vue') },
      { path: 'usage', name: 'settings-usage', component: () => import('../views/settings/Usage.vue') },
      { path: 'notifications', name: 'settings-notifications', component: () => import('../views/settings/Notifications.vue') },
      { path: 'theme', name: 'settings-theme', component: () => import('../views/settings/Theme.vue') },
      { path: 'security', name: 'settings-security', component: () => import('../views/settings/Security.vue') },
      { path: 'subscription', name: 'settings-subscription', component: () => import('../views/settings/Subscription.vue') },
    ],
  },
  {
    path: '/m',
    component: () => import('../layouts/MobileLayout.vue'),
    meta: { layout: 'mobile' },
    children: [
      { path: '', name: 'm-home', component: () => import('../views/mobile/Home.vue') },
      { path: 'chat', name: 'm-chat', component: () => import('../views/mobile/Chat.vue') },
      { path: 'docs', name: 'm-docs', component: () => import('../views/mobile/Documents.vue') },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('../views/NotFound.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to, _from, next) => {
  const user = useUserStore()
  if (!user.current) user.restoreSession()
  if (to.meta.requiresAuth && !user.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router
