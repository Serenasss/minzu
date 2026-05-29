import { ref, computed } from 'vue'

/**
 * 分页逻辑复用组合式函数
 * @param {Function} fetchFn - 获取数据的函数，接收 { page, page_size } 参数
 * @param {number} defaultPageSize - 默认每页条数
 * @returns {Object} 分页相关状态和方法
 */
export function usePagination(fetchFn, defaultPageSize = 12) {
  const list = ref([])
  const total = ref(0)
  const loading = ref(false)
  const currentPage = ref(1)
  const pageSize = ref(defaultPageSize)

  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

  /**
   * 加载数据
   * @param {Object} extraParams - 额外的查询参数
   */
  async function loadData(extraParams = {}) {
    loading.value = true
    try {
      const params = {
        page: currentPage.value,
        page_size: pageSize.value,
        ...extraParams,
      }
      const result = await fetchFn(params)
      // 处理不同后端返回格式
      if (Array.isArray(result)) {
        list.value = result
        total.value = result.length
      } else if (result && result.items) {
        list.value = result.items
        total.value = result.total || 0
      } else if (result && result.rows) {
        list.value = result.rows
        total.value = result.total || 0
      } else if (result && result.records) {
        list.value = result.records
        total.value = result.total || 0
      } else if (result && result.data) {
        list.value = result.data
        total.value = result.total || 0
      } else if (result && result.list) {
        list.value = result.list
        total.value = result.total || 0
      } else {
        list.value = result || []
        total.value = list.value.length
      }
    } catch (error) {
      console.error('加载数据失败:', error)
      list.value = []
      total.value = 0
    } finally {
      loading.value = false
    }
  }

  /**
   * 切换页码
   */
  function handlePageChange(page) {
    currentPage.value = page
    return page
  }

  /**
   * 切换每页条数
   */
  function handleSizeChange(size) {
    pageSize.value = size
    currentPage.value = 1
    return size
  }

  /**
   * 重置分页到第一页
   */
  function resetPage() {
    currentPage.value = 1
  }

  return {
    list,
    total,
    loading,
    currentPage,
    pageSize,
    totalPages,
    loadData,
    handlePageChange,
    handleSizeChange,
    resetPage,
  }
}
