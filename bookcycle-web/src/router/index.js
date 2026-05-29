import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
    meta: { requiresAuth: false, title: '首页' },
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { requiresAuth: false, title: '登录' },
  },
  {
    path: '/books/:id',
    name: 'book-detail',
    component: () => import('@/views/BookDetail.vue'),
    meta: { requiresAuth: false, title: '书籍详情' },
  },
  {
    path: '/publish',
    name: 'publish-book',
    component: () => import('@/views/PublishBook.vue'),
    meta: { requiresAuth: true, roles: ['user', 'admin'], title: '发布书籍' },
  },
  {
    path: '/books/:id/edit',
    name: 'edit-book',
    component: () => import('@/views/PublishBook.vue'),
    meta: { requiresAuth: true, roles: ['user', 'admin'], title: '编辑书籍' },
    props: true,
  },
  {
    path: '/my-books',
    name: 'my-books',
    component: () => import('@/views/MyBooks.vue'),
    meta: { requiresAuth: true, roles: ['user', 'admin'], title: '我的书籍' },
  },
  {
    path: '/profile',
    name: 'profile',
    component: () => import('@/views/ProfileView.vue'),
    meta: { requiresAuth: true, roles: ['user', 'admin'], title: '个人中心' },
  },
  // 管理员路由
  {
    path: '/admin/review',
    name: 'admin-review',
    component: () => import('@/views/admin/ReviewList.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '审核管理' },
  },
  {
    path: '/admin/review/:id',
    name: 'review-detail',
    component: () => import('@/views/admin/ReviewDetail.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '审核详情' },
  },
  {
    path: '/admin/categories',
    name: 'admin-categories',
    component: () => import('@/views/admin/CategoryManage.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '分类管理' },
  },
  {
    path: '/admin/tags',
    name: 'admin-tags',
    component: () => import('@/views/admin/TagManage.vue'),
    meta: { requiresAuth: true, roles: ['admin'], title: '标签管理' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { requiresAuth: false, title: '404' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  // 动态设置页面标题
  document.title = `${to.meta.title || 'BookCycle'} - 校园二手书交易平台`

  const token = localStorage.getItem('access_token')
  const userInfoStr = localStorage.getItem('user_info')
  let userRole = null
  if (userInfoStr) {
    try {
      userRole = JSON.parse(userInfoStr).role
    } catch {
      userRole = null
    }
  }

  const requiresAuth = to.meta.requiresAuth
  const allowedRoles = to.meta.roles

  // 已登录用户访问登录页，重定向到首页
  if (token && to.path === '/login') {
    const redirect = to.query.redirect || '/'
    return next(redirect)
  }

  // 不需要登录，直接放行
  if (!requiresAuth) {
    return next()
  }

  // 需要登录但未登录
  if (!token) {
    return next({
      path: '/login',
      query: { redirect: to.fullPath },
    })
  }

  // 需要特定角色
  if (allowedRoles && allowedRoles.length > 0) {
    if (!userRole || !allowedRoles.includes(userRole)) {
      return next({ path: '/403' })
    }
  }

  // 放行
  next()
})

export default router
