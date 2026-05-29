<template>
  <div class="book-filter">
    <el-form :inline="true" size="default" label-width="auto">
      <el-form-item label="分类">
        <el-select
          :model-value="filter.category_id"
          @update:model-value="updateField('category_id', $event)"
          placeholder="全部分类"
          clearable
          style="width: 160px"
          @change="emitFilter"
        >
          <el-option
            v-for="cat in categories"
            :key="cat.id"
            :label="cat.name"
            :value="cat.id"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="价格区间">
        <div class="price-range">
          <el-input-number
            :model-value="filter.price_min"
            @update:model-value="updateField('price_min', $event)"
            :min="0"
            :max="10000"
            :precision="2"
            size="small"
            placeholder="最低价"
            controls-position="right"
            style="width: 120px"
          />
          <span class="range-sep">—</span>
          <el-input-number
            :model-value="filter.price_max"
            @update:model-value="updateField('price_max', $event)"
            :min="0"
            :max="100000"
            :precision="2"
            size="small"
            placeholder="最高价"
            controls-position="right"
            style="width: 120px"
          />
        </div>
      </el-form-item>

      <el-form-item label="成色">
        <el-select
          :model-value="filter.condition"
          @update:model-value="updateField('condition', $event)"
          placeholder="全部成色"
          clearable
          style="width: 140px"
          @change="emitFilter"
        >
          <el-option
            v-for="item in conditions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="排序">
        <el-radio-group
          :model-value="filter.sort_by"
          @update:model-value="updateField('sort_by', $event); emitFilter()"
          size="small"
        >
          <el-radio-button
            v-for="opt in sortOptions"
            :key="opt.value"
            :value="opt.value"
          >
            {{ opt.label }}
          </el-radio-button>
        </el-radio-group>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="emitFilter">
          <el-icon><Search /></el-icon>
          筛选
        </el-button>
        <el-button @click="resetFilter">
          <el-icon><Refresh /></el-icon>
          重置
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { reactive, watch } from 'vue'
import { CONDITIONS, SORT_OPTIONS } from '@/utils/constants'

const props = defineProps({
  categories: {
    type: Array,
    default: () => [],
  },
})

const emit = defineEmits(['filter', 'reset'])

const conditions = CONDITIONS
const sortOptions = SORT_OPTIONS

// 使用组件内部响应式数据来管理筛选状态
const filter = reactive({
    category_id: null,
    price_min: null,
    price_max: null,
    condition: null,
    sort_by: 'created_at',
    sort_order: 'desc',
  })

function updateField(field, value) {
  filter[field] = value
}

function emitFilter() {
  emit('filter', { ...filter })
}

function resetFilter() {
  filter.category_id = null
  filter.price_min = null
  filter.price_max = null
  filter.condition = null
  filter.sort_by = 'created_at'
  filter.sort_order = 'desc'
  emit('reset')
}
</script>

<style lang="scss" scoped>
.book-filter {
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
  margin-bottom: 16px;

  .price-range {
    display: flex;
    align-items: center;
    gap: 4px;

    .range-sep {
      color: #c0c4cc;
    }
  }
}

@media (max-width: 768px) {
  .book-filter {
    :deep(.el-form--inline .el-form-item) {
      margin-right: 0;
      width: 100%;

      .el-form-item__content {
        width: 100%;
      }

      .el-select,
      .el-input-number {
        width: 100% !important;
      }

      .price-range {
        width: 100%;

        .el-input-number {
          flex: 1;
        }
      }
    }
  }
}
</style>

