import { defineStore } from 'pinia'
import { getCategoriesAPI } from '@/api/category'
import { getTagsAPI } from '@/api/tag'
import { getPendingReviewsAPI } from '@/api/review'

export const useAppStore = defineStore('app', {
  state: () => ({
    categories: [],
    tags: [],
    pendingCount: 0,
  }),

  actions: {
    /**
     * 获取分类数据（树形结构）
     */
    async fetchCategories() {
      try {
        this.categories = await getCategoriesAPI()
      } catch (error) {
        console.error('获取分类失败:', error)
      }
    },

    /**
     * 获取标签数据
     */
    async fetchTags() {
      try {
        this.tags = await getTagsAPI()
      } catch (error) {
        console.error('获取标签失败:', error)
      }
    },

    /**
     * 获取待审核数量（仅管理员）
     */
    async fetchPendingCount() {
      try {
        const data = await getPendingReviewsAPI({ page_size: 1 })
        this.pendingCount = data.total || data.count || 0
      } catch (error) {
        console.error('获取待审核数量失败:', error)
      }
    },

    /**
     * 初始化全局数据
     */
    async init() {
      await Promise.all([
        this.fetchCategories(),
        this.fetchTags(),
      ])
    },
  },
})
