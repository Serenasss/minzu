<template>
  <div class="page-container">
    <!-- 面包屑 -->
    <el-breadcrumb class="page-breadcrumb" separator="/">
      <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item>书籍详情</el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 加载中 -->
    <div v-if="loading" class="loading-state">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 404 -->
    <div v-else-if="!book" class="empty-state">
      <el-empty description="书籍不存在或已被下架" />
      <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
    </div>

    <!-- 书籍详情 -->
    <div v-else class="book-detail page-card">
      <div class="detail-layout">
        <!-- 左侧封面 -->
        <div class="detail-cover">
          <el-image
            :src="coverUrl"
            fit="contain"
            class="cover-image"
            :preview-src-list="[coverUrl]"
          >
            <template #error>
              <div class="cover-placeholder">
                <el-icon :size="60" color="#c0c4cc"><PictureFilled /></el-icon>
                <span>暂无封面</span>
              </div>
            </template>
          </el-image>
        </div>

        <!-- 右侧信息 -->
        <div class="detail-info">
          <h2 class="book-title">{{ book.title }}</h2>

          <div class="info-grid">
            <div class="info-item" v-if="book.author">
              <span class="label">作者</span>
              <span class="value">{{ book.author }}</span>
            </div>
            <div class="info-item" v-if="book.isbn">
              <span class="label">ISBN</span>
              <span class="value">{{ book.isbn }}</span>
            </div>
            <div class="info-item" v-if="book.category_name">
              <span class="label">分类</span>
              <el-tag size="small">{{ book.category_name }}</el-tag>
            </div>
          </div>

          <div class="price-section">
            <span class="price">¥{{ formatPrice(book.price) }}</span>
            <span v-if="book.original_price && book.original_price > book.price" class="original-price">
              ¥{{ formatPrice(book.original_price) }}
            </span>
          </div>

          <div class="meta-row">
            <el-tag v-if="book.condition" :type="conditionColor" size="small">
              {{ book.condition }}
            </el-tag>
            <span class="views">
              <el-icon><View /></el-icon>
              {{ book.views || 0 }} 次浏览
            </span>
          </div>

          <!-- 卖家信息 -->
          <div class="seller-info" v-if="book.seller_nickname">
            <el-icon><User /></el-icon>
            <span class="seller-name">{{ book.seller_nickname }}</span>
            <el-tag v-if="book.seller_credit_score" size="small" type="warning">
              信用分: {{ book.seller_credit_score }}
            </el-tag>
          </div>

          <!-- 标签 -->
          <div class="tags-section" v-if="book.tags && book.tags.length > 0">
            <el-tag
              v-for="tag in book.tags"
              :key="tag.id"
              size="small"
              class="tag-item"
            >
              {{ tag.name }}
            </el-tag>
          </div>

          <!-- 发布时间 -->
          <div class="publish-time" v-if="book.created_at">
            发布时间：{{ formatDateTime(book.created_at) }}
          </div>

          <!-- 操作按钮 -->
          <div class="action-buttons" v-if="isOwner">
            <el-button type="primary" @click="editBook">
              <el-icon><Edit /></el-icon>编辑
            </el-button>
            <el-button type="danger" @click="handleDelete">
              <el-icon><Delete /></el-icon>下架
            </el-button>
          </div>
        </div>
      </div>

      <!-- 描述区 -->
      <div class="description-section" v-if="book.description">
        <h3 class="section-title">书籍描述</h3>
        <el-card class="description-card" shadow="never">
          <p class="description-text" v-text="book.description" />
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { getBookDetailAPI, deleteBookAPI } from '@/api/book'
import { formatPrice, formatDateTime } from '@/utils/format'
import { CONDITION_COLORS } from '@/utils/constants'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const book = ref(null)
const loading = ref(true)

const coverUrl = computed(() => {
  if (!book.value) return ''
  const img = book.value.cover_image
  if (!img) return ''
  if (img.startsWith('http')) return img
  return `/uploads/${img.replace(/^\//, '')}`
})

const conditionColor = computed(() => {
  return CONDITION_COLORS[book.value?.condition] || ''
})

const isOwner = computed(() => {
  if (!authStore.isLoggedIn || !book.value) return false
  return authStore.user?.id === book.value.seller_id || authStore.isAdmin
})

onMounted(async () => {
  await loadBookDetail()
})

async function loadBookDetail() {
  loading.value = true
  try {
    const id = route.params.id
    book.value = await getBookDetailAPI(id)
  } catch (error) {
    console.error('获取书籍详情失败:', error)
    book.value = null
  } finally {
    loading.value = false
  }
}

function editBook() {
  router.push(`/books/${book.value.id}/edit`)
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm('确定要下架这本书吗？', '确认下架', {
      type: 'warning',
      confirmButtonText: '确定下架',
      cancelButtonText: '取消',
    })
    await deleteBookAPI(book.value.id)
    ElMessage.success('下架成功')
    router.push('/my-books')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('下架失败:', error)
    }
  }
}
</script>

<style lang="scss" scoped>
.loading-state {
  padding: 40px;
}

.detail-layout {
  display: flex;
  gap: 40px;

  @media (max-width: 768px) {
    flex-direction: column;
    gap: 24px;
  }
}

.detail-cover {
  flex-shrink: 0;
  width: 340px;

  @media (max-width: 768px) {
    width: 100%;
  }

  .cover-image {
    width: 100%;
    height: 400px;
    border-radius: 8px;
    background: #f5f7fa;
    object-fit: contain;
  }

  .cover-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 400px;
    background: #f5f7fa;
    border-radius: 8px;
    color: #c0c4cc;
    gap: 8px;
  }
}

.detail-info {
  flex: 1;
  min-width: 0;

  .book-title {
    font-size: 24px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 20px;
  }

  .info-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    margin-bottom: 16px;

    .info-item {
      display: flex;
      align-items: center;
      gap: 8px;

      .label {
        color: #909399;
        font-size: 14px;
      }

      .value {
        color: #303133;
        font-size: 14px;
      }
    }
  }

  .price-section {
    margin-bottom: 16px;

    .price {
      font-size: 28px;
      font-weight: 700;
      color: #f56c6c;
    }
  }

  .meta-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 16px;

    .views {
      display: flex;
      align-items: center;
      gap: 4px;
      color: #909399;
      font-size: 13px;
    }
  }

  .seller-info {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 12px;
    color: #606266;

    .seller-name {
      font-weight: 500;
    }
  }

  .tags-section {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 12px;

    .tag-item {
      border-radius: 4px;
    }
  }

  .publish-time {
    color: #909399;
    font-size: 13px;
    margin-bottom: 20px;
  }

  .action-buttons {
    display: flex;
    gap: 12px;
    margin-top: 20px;
  }
}

.description-section {
  margin-top: 40px;

  .section-title {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 12px;
    color: #303133;
  }

  .description-card {
    background: #fafafa;

    .description-text {
      white-space: pre-wrap;
      line-height: 1.8;
      color: #606266;
    }
  }
}
</style>
