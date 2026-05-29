<template>
  <div class="admin-container">
    <div class="page-header">
      <h2 class="page-title">分类管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>添加分类
      </el-button>
    </div>

    <div class="page-card">
      <!-- 加载中 -->
      <div v-if="loading" style="padding: 40px">
        <el-skeleton :rows="6" animated />
      </div>

      <!-- 空状态 -->
      <el-empty v-else-if="categories.length === 0" description="暂无分类" />

      <!-- 分类树 -->
      <el-tree
        v-else
        :data="categories"
        :props="treeProps"
        node-key="id"
        default-expand-all
        :expand-on-click-node="false"
        draggable
        @node-drag-end="handleDragEnd"
      >
        <template #default="{ node, data }">
          <div class="tree-node">
            <span class="node-name">{{ data.name }}</span>
            <span class="node-sort">排序: {{ data.sort_order || 0 }}</span>
            <span class="node-actions">
              <el-button
                size="small"
                text
                type="primary"
                @click="showEditDialog(data)"
              >
                编辑
              </el-button>
              <el-button
                size="small"
                text
                type="primary"
                @click="showAddChildDialog(data)"
              >
                添加子分类
              </el-button>
              <el-button
                size="small"
                text
                type="danger"
                @click="handleDelete(data)"
              >
                删除
              </el-button>
            </span>
          </div>
        </template>
      </el-tree>
    </div>

    <!-- 添加/编辑分类对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEditing ? '编辑分类' : '添加分类'"
      width="400px"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="分类名称" prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入分类名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="父级分类" v-if="!form.parent_id">
          <el-tree-select
            v-model="form.parent_id"
            :data="categories"
            :props="{ value: 'id', label: 'name', children: 'children' }"
            placeholder="选择父级分类（不选则为顶级分类）"
            clearable
            filterable
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="form.sort_order"
            :min="0"
            :max="999"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ isEditing ? '保存' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAppStore } from '@/stores/app'
import { getCategoriesAPI, createCategoryAPI, updateCategoryAPI, deleteCategoryAPI, resortCategoriesAPI } from '@/api/category'

const appStore = useAppStore()

const categories = ref([])
const loading = ref(true)
const dialogVisible = ref(false)
const submitting = ref(false)
const isEditing = ref(false)
const formRef = ref(null)

const treeProps = {
  value: 'id',
  label: 'name',
  children: 'children',
}

const form = reactive({
  id: null,
  name: '',
  parent_id: null,
  sort_order: 0,
})

const rules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { min: 1, max: 50, message: '名称长度为 1-50 字', trigger: 'blur' },
  ],
}

onMounted(() => {
  loadCategories()
})

async function loadCategories() {
  loading.value = true
  try {
    categories.value = await getCategoriesAPI()
  } catch (error) {
    console.error('加载分类失败:', error)
    categories.value = []
  } finally {
    loading.value = false
  }
}

function showAddDialog() {
  isEditing.value = false
  form.id = null
  form.name = ''
  form.parent_id = null
  form.sort_order = 0
  dialogVisible.value = true
}

function showAddChildDialog(data) {
  isEditing.value = false
  form.id = null
  form.name = ''
  form.parent_id = data.id
  form.sort_order = 0
  dialogVisible.value = true
}

function showEditDialog(data) {
  isEditing.value = true
  form.id = data.id
  form.name = data.name
  form.parent_id = data.parent_id || null
  form.sort_order = data.sort_order || 0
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
    if (isEditing.value) {
      await updateCategoryAPI(form.id, {
        name: form.name,
        parent_id: form.parent_id || undefined,
        sort_order: form.sort_order || 0,
      })
      ElMessage.success('编辑成功')
    } else {
      await createCategoryAPI({
        name: form.name,
        parent_id: form.parent_id || undefined,
        sort_order: form.sort_order || 0,
      })
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    await loadCategories()
    appStore.fetchCategories()
  } catch (error) {
    console.error('保存分类失败:', error)
  } finally {
    submitting.value = false
  }
}

async function handleDelete(data) {
  try {
    await ElMessageBox.confirm(
      `确定要删除分类"${data.name}"吗？${
        data.children?.length ? '（该分类下有子分类，删除后子分类将被移至根分类）' : ''
      }`,
      '确认删除',
      {
        type: 'warning',
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
      }
    )
    await deleteCategoryAPI(data.id)
    ElMessage.success('删除成功')
    await loadCategories()
    appStore.fetchCategories()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

async function handleDragEnd(draggingNode, dropNode, dropType, event) {
  // 拖拽排序后重新计算同层级下所有节点的排序值
  try {
    // 获取被拖拽节点的父容器（同层级的所有节点）
    const parent = draggingNode.parent
    if (!parent || !parent.childNodes) return

    // 收集该父节点下所有子节点，按拖拽后的顺序重新分配 sort_order
    const resortItems = parent.childNodes.map((child, index) => ({
      id: child.data.id,
      sort_order: (index + 1) * 10, // 按 10, 20, 30... 分配，留出插入空间
    }))

    await resortCategoriesAPI(resortItems)
    ElMessage.success('排序已更新')
    await loadCategories()
    appStore.fetchCategories()
  } catch (error) {
    console.error('更新排序失败:', error)
    await loadCategories()
  }
}
</script>

<style lang="scss" scoped>
.admin-container {
  max-width: 1000px;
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

.tree-node {
  display: flex;
  align-items: center;
  width: 100%;
  padding: 4px 0;

  .node-name {
    font-weight: 500;
    flex: 1;
  }

  .node-sort {
    color: #909399;
    font-size: 12px;
    margin-right: 16px;
  }

  .node-actions {
    flex-shrink: 0;
  }
}
</style>
