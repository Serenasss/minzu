<template>
  <div class="admin-container">
    <el-breadcrumb class="page-breadcrumb" separator="/">
      <el-breadcrumb-item :to="{ path: '/admin/review' }">审核管理</el-breadcrumb-item>
      <el-breadcrumb-item>审核详情</el-breadcrumb-item>
    </el-breadcrumb>

    <div v-if="loading" class="loading-state">
      <el-skeleton :rows="10" animated />
    </div>

    <div v-else-if="!book" class="empty-state">
      <el-empty description="书籍不存在" />
      <el-button type="primary" @click="$router.push('/admin/review')">返回审核列表</el-button>
    </div>

    <template v-else>
      <!-- 书籍信息 -->
      <div class="page-card detail-section">
        <div class="detail-layout">
          <div class="detail-cover">
            <el-image
              :src="coverUrl"
              fit="contain"
              class="cover-image"
              :preview-src-list="[coverUrl]"
            >
              <template #error>
                <div class="cover-placeholder">
                  <el-icon :size="48" color="#c0c4cc"><PictureFilled /></el-icon>
                </div>
              </template>
            </el-image>
          </div>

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
              <div class="info-item">
                <span class="label">卖家</span>
                <span class="value">{{ book.seller_nickname || '未知' }}</span>
                <span style="color: #909399; font-size: 12px">
                  ({{ maskPhone(book.seller_phone || '') }})
                </span>
              </div>
            </div>

            <div class="price-section">
              <span class="price">¥{{ formatPrice(book.price) }}</span>
              <span v-if="book.original_price" class="original-price">
                ¥{{ formatPrice(book.original_price) }}
              </span>
            </div>

            <div class="meta-info">
              <el-tag v-if="book.condition" :type="conditionColor" size="small">
                {{ book.condition }}
              </el-tag>
              <span class="status-tag">
                <el-tag :type="statusType(book.status)" size="small">
                  {{ statusLabel(book.status) }}
                </el-tag>
              </span>
            </div>

            <div class="publish-time">
              提交时间：{{ formatDateTime(book.created_at) }}
            </div>

            <!-- 操作区 -->
            <div class="action-buttons" v-if="book.status === 'pending'">
              <el-button
                type="success"
                size="large"
                :loading="approving"
                @click="handleApprove"
              >
                <el-icon><Check /></el-icon>审核通过
              </el-button>
              <el-button
                type="danger"
                size="large"
                :loading="rejecting"
                @click="showRejectDialog"
              >
                <el-icon><Close /></el-icon>拒绝
              </el-button>
            </div>
          </div>
        </div>

        <!-- 描述 -->
        <div class="description-section" v-if="book.description">
          <h3 class="section-title">书籍描述</h3>
          <el-card class="description-card" shadow="never">
            <p class="description-text" v-text="book.description" />
          </el-card>
        </div>
      </div>

      <!-- 审核历史 -->
      <div class="page-card history-section">
        <h3 class="section-title">审核历史</h3>
        <el-timeline v-if="reviewLogs.length > 0">
          <el-timeline-item
            v-for="log in reviewLogs"
            :key="log.id"
            :timestamp="formatDateTime(log.created_at)"
            :type="log.action === 'approve' ? 'success' : 'danger'"
          >
            <div class="log-content">
              <el-tag :type="log.action === 'approve' ? 'success' : 'danger'" size="small">
                {{ log.action === 'approve' ? '通过' : '拒绝' }}
              </el-tag>
              <span class="log-reviewer">审核人：{{ log.reviewer_name || '管理员' }}</span>
              <p v-if="log.reason" class="log-reason">理由：{{ log.reason }}</p>
            </div>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无审核记录" :image-size="80" />
      </div>
    </template>

    <!-- 拒绝理由对话框 -->
    <el-dialog
      v-model="rejectDialogVisible"
      title="拒绝理由"
      width="400px"
    >
      <el-form>
        <el-form-item label="拒绝理由" required>
          <el-input
            v-model="rejectReason"
            type="textarea"
            :rows="4"
            placeholder="请输入拒绝理由（必填）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="rejecting" @click="confirmReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getBookDetailAPI,
} from '@/api/book'
import {
  approveReviewAPI,
  rejectReviewAPI,
  getReviewLogsAPI,
} from '@/api/review'
import { useAppStore } from '@/stores/app'
import { formatPrice, formatDateTime, maskPhone } from '@/utils/format'
import { STATUS_MAP, STATUS_TYPE_MAP, CONDITION_COLORS } from '@/utils/constants'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

const book = ref(null)
const loading = ref(true)
const approving = ref(false)
const rejecting = ref(false)
const reviewLogs = ref([])

// 拒绝对话框
const rejectDialogVisible = ref(false)
const rejectReason = ref('')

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

function statusType(status) {
  return STATUS_TYPE_MAP[status] || ''
}

function statusLabel(status) {
  return STATUS_MAP[status] || status
}

onMounted(async () => {
  await loadDetail()
  await loadLogs()
})

async function loadDetail() {
  loading.value = true
  try {
    const id = route.params.id
    book.value = await getBookDetailAPI(id)
  } catch (error) {
    console.error('加载书籍详情失败:', error)
    book.value = null
  } finally {
    loading.value = false
  }
}

async function loadLogs() {
  try {
    const id = route.params.id
    const result = await getReviewLogsAPI({ book_id: id })
    reviewLogs.value = Array.isArray(result) ? result : result?.items || result?.rows || []
  } catch (error) {
    console.error('加载审核日志失败:', error)
    reviewLogs.value = []
  }
}

async function handleApprove() {
  try {
    await ElMessageBox.confirm(
      `确定要通过《${book.value.title}》的审核吗？`,
      '确认通过',
      {
        type: 'success',
        confirmButtonText: '确认通过',
        cancelButtonText: '取消',
      }
    )
    approving.value = true
    await approveReviewAPI(book.value.id)
    ElMessage.success('审核已通过')
    book.value.status = 'approved'
    appStore.fetchPendingCount()
    await loadLogs()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('审核通过失败:', error)
    }
  } finally {
    approving.value = false
  }
}

function showRejectDialog() {
  rejectReason.value = ''
  rejectDialogVisible.value = true
}

async function confirmReject() {
  if (!rejectReason.value.trim()) {
    ElMessage.warning('请输入拒绝理由')
    return
  }
  rejecting.value = true
  try {
    await rejectReviewAPI(book.value.id, rejectReason.value)
    ElMessage.success('已拒绝')
    rejectDialogVisible.value = false
    book.value.status = 'rejected'
    appStore.fetchPendingCount()
    await loadLogs()
  } catch (error) {
    console.error('拒绝失败:', error)
  } finally {
    rejecting.value = false
  }
}
</script>

<style lang="scss" scoped>
.admin-container {
  max-width: 1200px;
}

.loading-state {
  padding: 40px;
}

.detail-section {
  margin-bottom: 24px;

  .detail-layout {
    display: flex;
    gap: 40px;
    margin-bottom: 24px;

    @media (max-width: 768px) {
      flex-direction: column;
      gap: 20px;
    }
  }

  .detail-cover {
    flex-shrink: 0;
    width: 300px;

    @media (max-width: 768px) {
      width: 100%;
    }

    .cover-image {
      width: 100%;
      height: 360px;
      border-radius: 8px;
      background: #f5f7fa;
      object-fit: contain;
    }

    .cover-placeholder {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 100%;
      height: 360px;
      background: #f5f7fa;
      border-radius: 8px;
    }
  }

  .detail-info {
    flex: 1;

    .book-title {
      font-size: 22px;
      font-weight: 600;
      margin-bottom: 16px;
    }

    .info-grid {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 16px;

      .info-item {
        display: flex;
        align-items: center;
        gap: 6px;

        .label {
          color: #909399;
        }
      }
    }

    .price-section {
      margin-bottom: 12px;
    }

    .meta-info {
      display: flex;
      gap: 8px;
      margin-bottom: 12px;
    }

    .publish-time {
      color: #909399;
      font-size: 13px;
      margin-bottom: 20px;
    }

    .action-buttons {
      display: flex;
      gap: 16px;
      margin-top: 24px;
    }
  }
}

.description-section {
  .section-title {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 12px;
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

.history-section {
  .section-title {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 16px;
  }

  .log-content {
    display: flex;
    flex-direction: column;
    gap: 4px;

    .log-reviewer {
      font-size: 13px;
      color: #606266;
      margin-left: 8px;
    }

    .log-reason {
      font-size: 13px;
      color: #909399;
      margin: 4px 0 0;
    }
  }
}
</style>
