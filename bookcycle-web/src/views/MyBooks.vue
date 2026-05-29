<template>
  <div class="page-container">
    <h2 class="page-title">我的书籍</h2>

    <!-- Tab 切换 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="全部" name="all" />
      <el-tab-pane label="待审核" name="pending" />
      <el-tab-pane label="已通过" name="approved" />
      <el-tab-pane label="已拒绝" name="rejected" />
      <el-tab-pane label="已售出" name="sold" />
    </el-tabs>

    <!-- 加载状态 -->
    <div v-if="loading" style="padding: 40px 0">
      <el-skeleton :rows="4" animated />
    </div>

    <!-- 书籍列表 -->
    <div v-else-if="list.length > 0" class="my-books-list">
      <div
        v-for="book in list"
        :key="book.id"
        class="book-item page-card"
      >
        <div class="book-item-left">
          <el-image
            :src="getCoverUrl(book)"
            fit="cover"
            class="book-thumb"
          >
            <template #error>
              <div class="thumb-placeholder">
                <el-icon :size="24" color="#c0c4cc"><PictureFilled /></el-icon>
              </div>
            </template>
          </el-image>
          <div class="book-item-info">
            <h3 class="book-item-title">{{ book.title }}</h3>
            <p class="book-item-author" v-if="book.author">{{ book.author }}</p>
          </div>
        </div>

        <div class="book-item-center">
          <span class="price-highlight">¥{{ formatPrice(book.price) }}</span>
          <span v-if="book.original_price" class="original-price">
            ¥{{ formatPrice(book.original_price) }}
          </span>
        </div>

        <div class="book-item-right">
          <el-tag :type="statusType(book.status)" size="small">
            {{ statusLabel(book.status) }}
          </el-tag>

          <!-- 拒绝原因 -->
          <el-popover
            v-if="book.status === 'rejected' && book.review_reason"
            placement="top"
            :width="300"
            trigger="hover"
          >
            <template #reference>
              <el-icon class="reject-icon" color="#f56c6c"><WarningFilled /></el-icon>
            </template>
            <p><strong>拒绝原因：</strong>{{ book.review_reason }}</p>
          </el-popover>

          <div class="book-actions">
            <el-button
              size="small"
              type="primary"
              text
              @click="editBook(book)"
            >
              编辑
            </el-button>
            <el-button
              v-if="book.status === 'pending' || book.status === 'approved'"
              size="small"
              type="danger"
              text
              @click="deleteBook(book)"
            >
              下架
            </el-button>
            <el-button
              size="small"
              text
              @click="viewDetail(book)"
            >
              详情
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty v-else description="暂无书籍" />

    <!-- 分页 -->
    <div class="pagination-wrapper" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[12, 24, 36]"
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
import { ElMessageBox, ElMessage } from 'element-plus'
import { getMyBooksAPI, deleteBookAPI } from '@/api/book'
import { formatPrice } from '@/utils/format'
import { STATUS_MAP, STATUS_TYPE_MAP } from '@/utils/constants'

const router = useRouter()

const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const activeTab = ref('all')

onMounted(() => {
  loadMyBooks()
})

async function loadMyBooks() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
    }
    if (activeTab.value !== 'all') {
      params.status = activeTab.value
    }

    const result = await getMyBooksAPI(params)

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
    } else {
      list.value = result || []
      total.value = list.value.length
    }
  } catch (error) {
    console.error('加载我的书籍失败:', error)
    list.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function getCoverUrl(book) {
  const img = book.cover_image || (book.images && book.images[0])
  if (!img) return ''
  if (img.startsWith('http')) return img
  return `/uploads/${img.replace(/^\//, '')}`
}

function statusType(status) {
  return STATUS_TYPE_MAP[status] || ''
}

function statusLabel(status) {
  return STATUS_MAP[status] || status
}

function handleTabChange() {
  currentPage.value = 1
  loadMyBooks()
}

function handleSizeChange(size) {
  pageSize.value = size
  currentPage.value = 1
  loadMyBooks()
}

function handleCurrentChange(page) {
  currentPage.value = page
  loadMyBooks()
}

function editBook(book) {
  router.push(`/books/${book.id}/edit`)
}

async function deleteBook(book) {
  try {
    await ElMessageBox.confirm(`确定要下架《${book.title}》吗？`, '确认下架', {
      type: 'warning',
      confirmButtonText: '确定下架',
      cancelButtonText: '取消',
    })
    await deleteBookAPI(book.id)
    ElMessage.success('下架成功')
    loadMyBooks()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('下架失败:', error)
    }
  }
}

function viewDetail(book) {
  router.push(`/books/${book.id}`)
}
</script>

<style lang="scss" scoped>
.my-books-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.book-item {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  gap: 16px;

  .book-item-left {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    min-width: 0;

    .book-thumb {
      width: 80px;
      height: 80px;
      border-radius: 6px;
      flex-shrink: 0;
      object-fit: cover;
      background: #f5f7fa;
    }

    .thumb-placeholder {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 80px;
      height: 80px;
      background: #f5f7fa;
      border-radius: 6px;
    }

    .book-item-info {
      min-width: 0;

      .book-item-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 4px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .book-item-author {
        font-size: 13px;
        color: #909399;
        margin: 0;
      }
    }
  }

  .book-item-center {
    flex-shrink: 0;
    text-align: right;
    min-width: 100px;
  }

  .book-item-right {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;

    .reject-icon {
      cursor: pointer;
    }

    .book-actions {
      display: flex;
      gap: 4px;
      margin-left: 8px;
    }
  }
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  padding: 16px 0;
}

@media (max-width: 768px) {
  .book-item {
    flex-direction: column;
    align-items: flex-start;

    .book-item-left {
      width: 100%;
    }

    .book-item-center {
      text-align: left;
    }

    .book-item-right {
      width: 100%;
      justify-content: flex-start;
      flex-wrap: wrap;
    }
  }
}
</style>
