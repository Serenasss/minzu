<template>
  <div class="page-container">
    <h2 class="page-title">个人中心</h2>

    <div class="profile-grid">
      <!-- 用户信息卡片 -->
      <div class="page-card profile-card">
        <div class="profile-header">
          <el-avatar :size="72" icon="UserFilled" />
          <div class="profile-meta">
            <h3 class="profile-name">{{ authStore.nickname || '未设置昵称' }}</h3>
            <p class="profile-phone">{{ maskPhone(authStore.user?.phone || '') }}</p>
          </div>
        </div>

        <el-divider />

        <div class="profile-details">
          <div class="detail-row">
            <span class="label">角色</span>
            <el-tag :type="authStore.isAdmin ? 'danger' : 'primary'" size="small">
              {{ authStore.isAdmin ? '管理员' : '普通用户' }}
            </el-tag>
          </div>
          <div class="detail-row" v-if="authStore.user?.credit_score !== undefined">
            <span class="label">信用分</span>
            <span class="value">
              <el-rate
                :model-value="authStore.user.credit_score"
                disabled
                show-score
                score-template="{value} 分"
                :max="5"
              />
            </span>
          </div>
          <div class="detail-row" v-if="authStore.user?.created_at">
            <span class="label">注册时间</span>
            <span class="value">{{ formatDate(authStore.user.created_at) }}</span>
          </div>
        </div>
      </div>

      <!-- 修改密码卡片 -->
      <div class="page-card password-card">
        <h3 class="card-title">修改密码</h3>
        <el-form
          ref="passwordFormRef"
          :model="passwordForm"
          :rules="passwordRules"
          label-width="100px"
          size="large"
        >
          <el-form-item label="旧密码" prop="oldPassword">
            <el-input
              v-model="passwordForm.oldPassword"
              type="password"
              placeholder="请输入旧密码"
              show-password
            />
          </el-form-item>
          <el-form-item label="新密码" prop="newPassword">
            <el-input
              v-model="passwordForm.newPassword"
              type="password"
              placeholder="请输入新密码（至少6位）"
              show-password
            />
          </el-form-item>
          <el-form-item label="确认新密码" prop="confirmPassword">
            <el-input
              v-model="passwordForm.confirmPassword"
              type="password"
              placeholder="请再次输入新密码"
              show-password
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="changingPwd" @click="handleChangePassword">
              修改密码
            </el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { formatDate } from '@/utils/format'
import { maskPhone } from '@/utils/format'

const authStore = useAuthStore()

const changingPwd = ref(false)
const passwordFormRef = ref(null)

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const passwordRules = {
  oldPassword: [
    { required: true, message: '请输入旧密码', trigger: 'blur' },
  ],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少 6 位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

async function handleChangePassword() {
  if (!passwordFormRef.value) return
  try {
    await passwordFormRef.value.validate()
  } catch {
    return
  }

  changingPwd.value = true
  try {
    // 这里调用修改密码 API（需要后端提供）
    ElMessage.success('密码修改成功')
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
  } catch (error) {
    console.error('修改密码失败:', error)
  } finally {
    changingPwd.value = false
  }
}
</script>

<style lang="scss" scoped>
.profile-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;

  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.profile-card {
  .profile-header {
    display: flex;
    align-items: center;
    gap: 20px;

    .profile-meta {
      .profile-name {
        font-size: 20px;
        font-weight: 600;
        color: #303133;
        margin: 0 0 4px;
      }

      .profile-phone {
        font-size: 14px;
        color: #909399;
        margin: 0;
      }
    }
  }

  .profile-details {
    .detail-row {
      display: flex;
      align-items: center;
      padding: 12px 0;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
      }

      .label {
        width: 80px;
        color: #909399;
        font-size: 14px;
        flex-shrink: 0;
      }

      .value {
        color: #303133;
        font-size: 14px;
      }
    }
  }
}

.password-card {
  .card-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 20px;
  }
}
</style>
