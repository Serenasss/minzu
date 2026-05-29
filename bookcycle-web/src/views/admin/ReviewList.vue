<template>
  <div class="admin-container">
    <div class="page-header">
      <h2 class="page-title">审核管理</h2>
      <el-badge
        v-if="pendingCount > 0"
        :value="pendingCount"
        class="pending-badge"
      >
        <el-tag type="warning">待审核</el-tag>
      </el-badge>
    </div>

    <!-- 统计区 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="24" :sm="8">
        <div class="stat-card">
          <div class="stat-value">{{ stats.pending || 0 }}</div>
          <div class="stat-label">待审核</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="stat-card">
          <div class="stat-value" style="color: #67c23a">{{ stats.today_approved || 0 }}</div>
          <div class="stat-label">今日通过</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8">
        <div class="stat-card">
          <div class="stat-value" style="color: #409eff">{{ stats.total_reviewed || 0 }}</div>
          <div class="stat-label">总计审核</div>
        </div>
      </el-col>
    </el-row>

    <!-- 批量操作栏 -->
    <div v-if="selectedIds.length > 0" class="batch-bar">
      <span class="batch-info">已选择 {{ selectedIds.length }} 本</span>
      <el-button type="success" @click="batchApprove">
        <el-icon><Check /></el-icon>批量通过
      </el-button>
      <el-button type="danger" @click="showBatchRejectDialog = true">
        <el-icon><Close /></el-icon>批量拒绝
      </el-button>
      <el-button @click="selectedIds = []">取消选择</el-button>
    </div>

    <!-- 表格 -->
    <div class="page-card">
      <el-table
        :data="list"
        v-loading="loading"
        style="width: 100%"
        @selection-change="handleSelectionChange"
        row-key="id"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column label="封面" width="80">
          <template #default="{ row }">
            <el-image
              :src="getCoverUrl(row)"
              fit="cover"
              style="width: 48px; height: 48px; border-radius: 4px"
            >
              <template #error>
                <div style="width: 48px; height: 48px; background: #f5f7fa; border-radius: 4px; display: flex; align-items: center; justify-content: center;">
                  <el-icon color="#c0c4cc" :size="20"><PictureFilled /></el-icon>
                </div>
              </template>
            </el-image>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="书名" min-width="180" show-overflow-tooltip />
        <el-table-column label="卖家" width="160">
          <template #default="{ row }">
            <div>
              <div>{{ row.seller_nickname || '未知用户' }}</div>
              <div style="font-size: 12px; color: #909399">
                {{ maskPhone(row.seller_phone || '') }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="价格" width="120">
          <template #default="{ row }">
            <span class="price-highlight">¥{{ formatPrice(row.price) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="condition" label="成色" width="90" />
        <el-table-column label="提交时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="等待" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="getWaitType(row.created_at)">
              {{ waitDuration(row.created_at) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              type="success"
              @click="approveBook(row)"
            >
              通过
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="showRejectDialog(row)"
            >
              拒绝
            </el-button>
            <el-button
              size="small"
              text
              @click="viewDetail(row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 30, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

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

    <!-- 批量拒绝对话框 -->
    <el-dialog
      v-model="showBatchRejectDialog"
      title="批量拒绝"
      width="400px"
    >
      <p style="margin-bottom: 12px; color: #606266">
        将拒绝已选择的 {{ selectedIds.length }} 本书籍
      </p>
      <el-form>
        <el-form-item label="拒绝理由" required>
          <el-input
            v-model="batchRejectReason"
            type="textarea"
            :rows="4"
            placeholder="请输入拒绝理由（必填）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showBatchRejectDialog = false">取消</el-button>
        <el-button type="danger" :loading="batchRejecting" @click="confirmBatchReject">
          批量拒绝
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores/app'
import {
  getPendingReviewsAPI,
  approveReviewAPI,
  rejectReviewAPI,
  batchReviewAPI,
  getReviewStatsAPI,
} from '@/api/review'
import { formatPrice, formatDateTime, maskPhone, waitDuration } from '@/utils/format'

const router = useRouter()
const appStore = useAppStore()

const list = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const selectedIds = ref([])
const pendingCount = ref(0)

const stats = reactive({
  pending: 0,
  today_approved: 0,
  total_reviewed: 0,
})

// 拒绝相关
const rejectDialogVisible = ref(false)
const rejectReason = ref('')
const rejecting = ref(false)
const currentRejectBook = ref(null)

// 批量拒绝
const showBatchRejectDialog = ref(false)
const batchRejectReason = ref('')
const batchRejecting = ref(false)

onMounted(() => {
  loadData()
  loadStats()
})

async function loadData() {
  loading.value = true
  try {
    const result = await getPendingReviewsAPI({
      page: currentPage.value,
      page_size: pageSize.value,
    })

    if (Array.isArray(result)) {
      list.value = result
      total.value = result.length
    } else if (result?.items) {
      list.value = result.items
      total.value = result.total || 0
    } else if (result?.rows) {
      list.value = result.rows
      total.value = result.total || 0
    } else {
      list.value = result || []
      total.value = list.value.length
    }
  } catch (error) {
    console.error('加载审核列表失败:', error)
    list.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

async function loadStats() {
  try {
    const data = await getReviewStatsAPI()
    stats.pending = data.pending_count || 0
    stats.today_approved = data.today_approved || 0
    stats.total_reviewed = data.total_reviewed || 0
    pendingCount.value = data.pending_count || 0
    appStore.pendingCount = data.pending_count || 0
  } catch (error) {
    console.error('加载审核统计失败:', error)
  }
}

function getCoverUrl(book) {
  const img = book.cover_image || (book.images && book.images[0])
  if (!img) return ''
  if (img.startsWith('http')) return img
  return `/uploads/${img.replace(/^\//, '')}`
}

function getWaitType(createdAt) {
  const diff = Date.now() - new Date(createdAt).getTime()
  const hours = diff / (1000 * 60 * 60)
  if (hours > 24) return 'danger'
  if (hours > 12) return 'warning'
  return 'info'
}

function handleSelectionChange(selection) {
  selectedIds.value = selection.map((item) => item.id)
}

function handleSizeChange(size) {
  pageSize.value = size
  currentPage.value = 1
  loadData()
}

function handleCurrentChange(page) {
  currentPage.value = page
  loadData()
}

async function approveBook(book) {
  try {
    await ElMessageBox.confirm(
      `确定要通过《${book.title}》的审核吗？`,
      '确认通过',
      {
        type: 'success',
        confirmButtonText: '确认通过',
        cancelButtonText: '取消',
      }
    )
    await approveReviewAPI(book.id)
    ElMessage.success('已通过')
    loadData()
    loadStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('审核通过失败:', error)
    }
  }
}

function showRejectDialog(book) {
  currentRejectBook.value = book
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



    await rejectReviewAPI(currentRejectBook.value.id, rejectReason.value)
    ElMessage.success('已拒绝')
    rejectDialogVisible.value = false
    loadData()
    loadStats()
  } catch (error) {
    console.error('拒绝失败:', error)
  } finally {
    rejecting.value = false
  }
}

async function batchApprove() {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请选择要审核的书籍')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要通过 ${selectedIds.value.length} 本书的审核吗？`,
      '批量通过',
      { type: 'success', confirmButtonText: '确认', cancelButtonText: '取消' }
    )
    await batchReviewAPI({
      ids: selectedIds.value,
      action: 'approve',
    })
    ElMessage.success('批量通过成功')
    selectedIds.value = []
    loadData()
    loadStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量通过失败:', error)
    }
  }
}

async function confirmBatchReject() {
  if (!batchRejectReason.value.trim()) {
    ElMessage.warning('请输入拒绝理由')
    return
  }
  batchRejecting.value = true
  try {
    await batchReviewAPI({
      ids: selectedIds.value,
      action: 'reject',
      reason: batchRejectReason.value,
    })
    ElMessage.success('批量拒绝成功')
    showBatchRejectDialog.value = false
    selectedIds.value = []
    batchRejectReason.value = ''
    loadData()
    loadStats()
  } catch (error) {
    console.error('批量拒绝失败:', error)
  } finally {
    batchRejecting.value = false
  }
}

function viewDetail(book) {
  router.push(`/admin/review/${book.id}`)
}
</script>

<style lang="scss" scoped>
.admin-container {
  max-width: 1400px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;

  .page-title {
    margin-bottom: 0;
  }

  .pending-badge {
    :deep(.el-badge__content) {
      background-color: #e6a23c;
    }
  }
}

.stats-row {
  margin-bottom: 16px;

  .stat-card {
    background: #fff;
    border-radius: 8px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);

    .stat-value {
      font-size: 32px;
      font-weight: 700;
      color: #e6a23c;
      margin-bottom: 4px;
    }

    .stat-label {
      font-size: 14px;
      color: #909399;
    }
  }
}

.batch-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #ecf5ff;
  border-radius: 8px;
  margin-bottom: 16px;

  .batch-info {
    font-size: 14px;
    color: #409eff;
    font-weight: 500;
  }
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 16px;
  padding: 16px 0;
}
</style>
