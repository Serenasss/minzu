<template>
  <div class="page-container">
    <!-- 面包屑 -->
    <el-breadcrumb class="page-breadcrumb" separator="/">
      <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item>{{ isEdit ? '编辑书籍' : '发布书籍' }}</el-breadcrumb-item>
    </el-breadcrumb>

    <div class="page-card">
      <h2 class="page-title">{{ isEdit ? '编辑书籍' : '发布书籍' }}</h2>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        size="large"
        class="publish-form"
      >
        <el-form-item label="书名" prop="title">
          <el-input
            v-model="form.title"
            placeholder="请输入书名"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="作者" prop="author">
          <el-input
            v-model="form.author"
            placeholder="请输入作者"
            maxlength="100"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="ISBN" prop="isbn">
          <el-input
            v-model="form.isbn"
            placeholder="请输入13位ISBN（可选）"
            maxlength="13"
          />
        </el-form-item>

        <el-form-item label="分类" prop="category_id">
          <el-tree-select
            v-model="form.category_id"
            :data="appStore.categories"
            :props="{
              value: 'id',
              label: 'name',
              children: 'children',
              checkStrictly: true,
            }"
            placeholder="请选择分类"
            style="width: 100%"
            clearable
            filterable
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="原价" prop="original_price">
              <el-input-number
                v-model="form.original_price"
                :min="0.01"
                :max="99999.99"
                :precision="2"
                :step="1"
                style="width: 100%"
                placeholder="原价"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="售价" prop="price">
              <el-input-number
                v-model="form.price"
                :min="0.01"
                :max="form.original_price || 99999.99"
                :precision="2"
                :step="1"
                style="width: 100%"
                placeholder="售价"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="成色" prop="condition">
          <el-select v-model="form.condition" placeholder="请选择成色" style="width: 200px">
            <el-option
              v-for="item in conditions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="6"
            maxlength="2000"
            show-word-limit
            placeholder="请描述书籍的状况、使用痕迹等信息..."
          />
        </el-form-item>

        <el-form-item label="封面图片">
          <UploadImage ref="uploadImageRef" v-model="form.uploadFiles" :max-count="9" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '提交审核' }}
          </el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAppStore } from '@/stores/app'
import { publishBookAPI, getBookDetailAPI, updateBookAPI, uploadBookImageAPI } from '@/api/book'
import { CONDITIONS } from '@/utils/constants'
import UploadImage from '@/components/UploadImage.vue'

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

const formRef = ref(null)
const uploadImageRef = ref(null)
const submitting = ref(false)
const conditions = CONDITIONS

// 判断是否为编辑模式
const isEdit = computed(() => route.params.id && route.path.includes('/edit'))
const bookId = computed(() => route.params.id)

// 表单数据
const form = reactive({
  title: '',
  author: '',
  isbn: '',
  category_id: null,
  original_price: null,
  price: null,
  condition: '',
  description: '',
  uploadFiles: [],
})

// 表单校验规则
const rules = {
  title: [
    { required: true, message: '请输入书名', trigger: 'blur' },
    { min: 1, max: 200, message: '书名长度为 1-200 字', trigger: 'blur' },
  ],
  author: [
    { required: true, message: '请输入作者', trigger: 'blur' },
    { min: 1, max: 100, message: '作者长度为 1-100 字', trigger: 'blur' },
  ],
  isbn: [
    {
      pattern: /^\d{13}$/,
      message: 'ISBN 必须为 13 位数字',
      trigger: 'blur',
    },
  ],
  category_id: [
    { required: true, message: '请选择分类', trigger: 'change' },
  ],
  original_price: [
    { required: true, message: '请输入原价', trigger: 'blur' },
    {
      type: 'number',
      min: 0.01,
      message: '原价必须大于 0',
      trigger: 'blur',
    },
  ],
  price: [
    { required: true, message: '请输入售价', trigger: 'blur' },
    {
      type: 'number',
      min: 0.01,
      message: '售价必须大于 0',
      trigger: 'blur',
    },
    {
      validator: (rule, value, callback) => {
        if (form.original_price && value > form.original_price) {
          callback(new Error('售价不能高于原价'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
  condition: [
    { required: true, message: '请选择成色', trigger: 'change' },
  ],
  description: [
    { max: 2000, message: '描述不超过 2000 字', trigger: 'blur' },
  ],
}

onMounted(async () => {
  if (isEdit.value && bookId.value) {
    await loadBookForEdit()
  }
})

async function loadBookForEdit() {
  try {
    const data = await getBookDetailAPI(bookId.value)
    form.title = data.title || ''
    form.author = data.author || ''
    form.isbn = data.isbn || ''
    form.category_id = data.category_id
    // Map category name from backend to category ID for tree-select
    if (!form.category_id && data.category) {
      const catId = findCategoryIdByName(appStore.categories, data.category)
      if (catId) form.category_id = catId
    }
    form.original_price = data.original_price
    form.price = data.price
    form.condition = data.condition || ''
    form.description = data.description || ''
    // 如果有封面图片，添加到上传列表
    if (data.cover_image) {
      form.uploadFiles = [{ url: `/uploads/${data.cover_image.replace(/^\//, '')}` }]
    }
  } catch (error) {
    ElMessage.error('加载书籍信息失败')
    router.push('/my-books')
  }
}

// 工具函数：根据分类名称查找分类ID
function findCategoryIdByName(categories, name) {
  for (const cat of categories) {
    if (cat.name === name) return cat.id
    if (cat.children) {
      const found = findCategoryIdByName(cat.children, name)
      if (found) return found
    }
  }
  return null
}

// 工具函数：根据分类ID查找分类名称
function findCategoryNameById(categories, id) {
  for (const cat of categories) {
    if (cat.id === id) return cat.name
    if (cat.children) {
      const found = findCategoryNameById(cat.children, id)
      if (found) return found
    }
  }
  return null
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
    const categoryName = findCategoryNameById(appStore.categories, form.category_id)

    const bookData = {
      title: form.title,
      author: form.author,
      isbn: form.isbn || undefined,
      category: categoryName || (typeof form.category_id === 'string' ? form.category_id : ''),
      original_price: form.original_price,
      price: form.price,
      condition: form.condition,
      description: form.description || undefined,
    }

    let result
    if (isEdit.value) {
      await updateBookAPI(bookId.value, bookData)
      ElMessage.success('修改已保存')
      // 上传新图片（如果有）
      await uploadNewImages(bookId.value)
      router.push(`/books/${bookId.value}`)
    } else {
      result = await publishBookAPI(bookData)
      const newBookId = result?.id || result?.book_id
      if (newBookId) {
        await uploadNewImages(newBookId)
        ElMessage.success('发布成功，等待管理员审核')
        router.push('/my-books')
      } else {
        ElMessage.success('发布成功，等待管理员审核')
        router.push('/my-books')
      }
    }
  } catch (error) {
    console.error('保存失败:', error)
  } finally {
    submitting.value = false
  }
}

async function uploadNewImages(bookId) {
  // 从 UploadImage 组件获取待上传的文件
  const filesToUpload = uploadImageRef.value?.getPendingFiles() || []
  if (filesToUpload.length === 0) return

  let successCount = 0
  for (const file of filesToUpload) {
    const formData = new FormData()
    formData.append('file', file)
    try {
      await uploadBookImageAPI(bookId, formData)
      successCount++
    } catch (error) {
      console.error('上传图片失败:', error)
    }
  }

  if (successCount > 0) {
    ElMessage.success(`成功上传 ${successCount} 张图片`)
    // 清空上传组件中的待上传文件
    uploadImageRef.value?.clearFiles()
  }
}
</script>

<style lang="scss" scoped>
.publish-form {
  max-width: 800px;
}

@media (max-width: 768px) {
  .publish-form {
    max-width: 100%;
  }
}
</style>
