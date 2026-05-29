<template>
  <div class="page-container">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索书名、作者、ISBN..."
        size="large"
        clearable
        @keyup.enter="handleSearch"
        @clear="handleSearch"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
        <template #append>
          <el-button @click="handleSearch" type="primary">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
        </template>
      </el-input>
    </div>

    <!-- 筛选栏 -->
    <BookFilter
      :categories="appStore.categories"
      @filter="handleFilter"
      @reset="handleReset"
    />

    <!-- 加载状态 -->
    <div v-if="loading && list.length === 0" class="skeleton-grid">
      <el-row :gutter="16">
        <el-col
          v-for="n in 8"
          :key="n"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
          :xl="4"
          style="margin-bottom: 16px"
        >
          <el-card shadow="hover">
            <el-skeleton :rows="5" animated />
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 书籍网格 -->
    <div v-else-if="list.length > 0" class="book-grid">
      <el-row :gutter="16">
        <el-col
          v-for="book in list"
          :key="book.id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
          :xl="4"
          style="margin-bottom: 16px"
        >
          <BookCard :book="book" />
        </el-col>
      </el-row>
    </div>

    <!-- 空状态 -->
    <el-empty v-else description="暂无书籍" />

    <!-- 分页 -->
    <div class="pagination-wrapper" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[12, 24, 36, 48]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        background
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { getBooksAPI, searchBooksAPI } from '@/api/book'
import BookFilter from '@/components/BookFilter.vue'
import BookCard from '@/components/BookCard.vue'

const router = useRouter()
const appStore = useAppStore()

const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const searchKeyword = ref('')

// 查询参数（与后端 BookSearchParams 对应）
const queryParams = ref({
  sort_by: 'created_at',
  sort_order: 'desc',
})

onMounted(async () => {
  await loadBooks()
})

async function loadBooks() {
  loading.value = true
  try {
    const hasSearch = !!searchKeyword.value
    const baseParams = {
      page: currentPage.value,
      page_size: pageSize.value,
      ...queryParams.value,
    }

    // 排序值映射：前端常量值 -> 后端接受的值
    const sortFieldMap = {
      'created_at': { sort_by: 'created_at', sort_order: 'desc' },
      'price_asc': { sort_by: 'price', sort_order: 'asc' },
      'price_desc': { sort_by: 'price', sort_order: 'desc' },
      'views': { sort_by: 'view_count', sort_order: 'desc' },
    }
    const sortDef = sortFieldMap[baseParams.sort_by] || sortFieldMap['created_at']

    let result
    if (hasSearch) {
      // 搜索模式 -> /search API（参数：q, category_id, price_min, price_max, condition, sort）
      const searchParams = {
        q: searchKeyword.value,
        page: baseParams.page,
        page_size: baseParams.page_size,
        sort: sortDef.sort_by,
      }
      if (baseParams.category_id) searchParams.category_id = baseParams.category_id
      if (baseParams.price_min != null) searchParams.price_min = baseParams.price_min
      if (baseParams.price_max != null) searchParams.price_max = baseParams.price_max
      if (baseParams.condition) searchParams.condition = baseParams.condition

      result = await searchBooksAPI(searchParams)
    } else {
      // 浏览模式 -> /books API（参数：keyword, category, min_price, max_price, condition, sort_by, sort_order）
      const bookParams = {
        page: baseParams.page,
        page_size: baseParams.page_size,
        sort_by: sortDef.sort_by,
        sort_order: sortDef.sort_order,
      }

      // 分类 ID -> 分类名称
      if (baseParams.category_id) {
        const cat = appStore.categories.find(c => c.id === baseParams.category_id)
        if (cat) bookParams.category = cat.name
      }

      // 价格映射
      if (baseParams.price_min != null) bookParams.min_price = baseParams.price_min
      if (baseParams.price_max != null) bookParams.max_price = baseParams.price_max

      // 成色
      if (baseParams.condition) bookParams.condition = baseParams.condition

      result = await getBooksAPI(bookParams)
    }

    // 处理不同格式的返回
    if (Array.isArray(result)) {
      list.value = result
      total.value = result.length
    } else if (result?.items) {
      list.value = result.items
      total.value = result.total || 0
    } else if (result?.rows) {
      list.value = result.rows
      total.value = result.total || 0
    } else if (result?.records) {
      list.value = result.records
      total.value = result.total || 0
    } else if (result?.data) {
      list.value = result.data
      total.value = result.total || 0
    } else if (result?.list) {
      list.value = result.list
      total.value = result.total || 0
    } else {
      list.value = Array.isArray(result) ? result : []
      total.value = list.value.length
    }
  } catch (error) {
    console.error('加载书籍失败:', error)
    list.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  loadBooks()
}

function handleFilter(params) {
  queryParams.value = params
  currentPage.value = 1
  loadBooks()
}

function handleReset() {
  queryParams.value = { sort_by: 'created_at', sort_order: 'desc' }
  searchKeyword.value = ''
  currentPage.value = 1
  loadBooks()
}

function handleSizeChange(size) {
  pageSize.value = size
  currentPage.value = 1
  loadBooks()
}

function handleCurrentChange(page) {
  currentPage.value = page
  loadBooks()
}
</script>

<style lang="scss" scoped>
.search-bar {
  margin-bottom: 16px;
}

.skeleton-grid {
  :deep(.el-card__body) {
    padding: 16px;
  }
}

.book-grid {
  min-height: 300px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  padding: 16px 0;
}
</style>
