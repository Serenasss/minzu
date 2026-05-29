<template>
  <div class="admin-container">
    <div class="page-header">
      <h2 class="page-title">标签管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>添加标签
      </el-button>
    </div>

    <div class="page-card">
      <!-- 加载中 -->
      <div v-if="loading" style="padding: 40px">
        <el-skeleton :rows="4" animated />
      </div>

      <!-- 空状态 -->
      <el-empty v-else-if="tags.length === 0" description="暂无标签" />

      <!-- 标签列表 -->
      <div v-else class="tags-list">
        <div
          v-for="tag in tags"
          :key="tag.id"
          class="tag-item"
        >
          <el-tag closable @close="handleDelete(tag)">
            {{ tag.name }}
          </el-tag>
        </div>
      </div>
    </div>

    <!-- 添加标签对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="添加标签"
      width="400px"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="标签名称" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入标签名称"
            maxlength="30"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          添加
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores/app'
import { getTagsAPI, createTagAPI, deleteTagAPI } from '@/api/tag'

const appStore = useAppStore()

const tags = ref([])
const loading = ref(true)
const dialogVisible = ref(false)
const submitting = ref(false)
const formRef = ref(null)

const form = reactive({
  name: '',
})

const rules = {
  name: [
    { required: true, message: '请输入标签名称', trigger: 'blur' },
    { min: 1, max: 30, message: '名称长度为 1-30 字', trigger: 'blur' },
  ],
}

onMounted(() => {
  loadTags()
})

async function loadTags() {
  loading.value = true
  try {
    tags.value = await getTagsAPI()
  } catch (error) {
    console.error('加载标签失败:', error)
    tags.value = []
  } finally {
    loading.value = false
  }
}

function showAddDialog() {
  form.name = ''
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    await createTagAPI({ name: form.name })
    ElMessage.success('添加成功')
    dialogVisible.value = false
    await loadTags()
    appStore.fetchTags()
  } catch (error) {
    console.error('添加标签失败:', error)
  } finally {
    submitting.value = false
  }
}

async function handleDelete(tag) {
  try {
    await ElMessageBox.confirm(
      `确定要删除标签"${tag.name}"吗？`,
      '确认删除',
      {
        type: 'warning',
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
      }
    )
    await deleteTagAPI(tag.id)
    ElMessage.success('删除成功')
    await loadTags()
    appStore.fetchTags()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}
</script>

<style lang="scss" scoped>
.admin-container {
  max-width: 800px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;

  .page-title {
    margin-bottom: 0;
  }
}

.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  .tag-item {
    :deep(.el-tag) {
      font-size: 14px;
      padding: 6px 12px;
    }
  }
}
</style>
