<template>
  <div class="statistics">
    <div class="page-header">
      <h1 class="page-title">统计信息</h1>
      <p class="page-subtitle">查看棉花病害识别的历史记录和数据分析</p>
    </div>
    
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="总预测次数" :value="statistics.total_predictions">
            <template #prefix>
              <el-icon color="#409eff"><DataAnalysis /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="处理图片数" :value="statistics.total_images">
            <template #prefix>
              <el-icon color="#67c23a"><Picture /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="检测病害数" :value="totalDetections">
            <template #prefix>
              <el-icon color="#e6a23c"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="最后更新" :value="lastUpdateTime" :value-style="{ fontSize: '14px' }">
            <template #prefix>
              <el-icon color="#909399"><Clock /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <el-icon><TrendCharts /></el-icon>
              <span>病害分布</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="Object.keys(diseaseCounts).length > 0" class="disease-chart">
            <div
              v-for="(count, disease) in diseaseCounts"
              :key="disease"
              class="disease-item"
            >
              <div class="disease-info">
                <el-tag :type="getDiseaseTagType(disease)" size="large">
                  {{ formatDiseaseName(disease) }}
                </el-tag>
                <el-tag type="info">{{ count }} 次</el-tag>
              </div>
              <el-progress
                :percentage="getDiseasePercentage(count)"
                :color="getDiseaseColor(disease)"
              />
            </div>
          </div>

          <el-empty v-else description="暂无病害数据" />
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <el-icon><DataLine /></el-icon>
              <span>热门病害</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="topDiseases.length > 0" class="top-diseases">
            <el-timeline>
              <el-timeline-item
                v-for="(item, index) in topDiseases"
                :key="item.disease"
                :timestamp="`${item.count} 次`"
                placement="top"
                :type="getTimelineType(index)"
              >
                <el-tag :type="getDiseaseTagType(item.disease)" size="large">
                  {{ formatDiseaseName(item.disease) }}
                </el-tag>
              </el-timeline-item>
            </el-timeline>
          </div>

          <el-empty v-else description="暂无热门病害数据" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card shadow="hover" class="daily-card">
          <template #header>
            <div class="card-header">
              <el-icon><Calendar /></el-icon>
              <span>每日统计</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="Object.keys(dailyStats).length > 0">
            <el-table :data="dailyTableData" stripe style="width: 100%">
              <el-table-column prop="date" label="日期" width="180" />
              <el-table-column prop="predictions" label="预测次数" width="120" />
              <el-table-column prop="images" label="图片数" width="120" />
              <el-table-column label="病害分布">
                <template #default="scope">
                  <el-space wrap>
                    <el-tag
                      v-for="(count, disease) in scope.row.disease_counts"
                      :key="disease"
                      :type="getDiseaseTagType(disease)"
                      size="small"
                    >
                      {{ formatDiseaseName(disease) }}: {{ count }}
                    </el-tag>
                  </el-space>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <el-empty v-else description="暂无每日统计数据" />
        </el-card>
      </el-col>
    </el-row>

    <el-row style="margin-top: 20px">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Operation /></el-icon>
              <span>操作</span>
            </div>
          </template>

          <div class="action-buttons">
            <el-button type="primary" @click="fetchStatistics" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新统计
            </el-button>
            <el-button type="danger" @click="handleReset" :loading="resetting">
              <el-icon><Delete /></el-icon>
              重置统计
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getStatistics, getTopDiseases, resetStatistics } from '@/api'

const loading = ref(false)
const resetting = ref(false)
const statistics = ref({
  total_predictions: 0,
  total_images: 0,
  disease_counts: {},
  daily_stats: {},
  last_updated: ''
})

const diseaseNames = {
  'blight': '枯萎病',
  'curl': '卷叶病',
  'grey mildew': '灰霉病',
  'healthy': '健康',
  'leaf spot': '叶斑病',
  'wilt': '青枯病'
}

const diseaseCounts = computed(() => statistics.value.disease_counts || {})

const totalDetections = computed(() => {
  return Object.values(diseaseCounts.value).reduce((sum, count) => sum + count, 0)
})

const topDiseases = computed(() => {
  const diseases = Object.entries(diseaseCounts.value)
    .map(([disease, count]) => ({ disease, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 5)
  return diseases
})

const dailyStats = computed(() => statistics.value.daily_stats || {})

const dailyTableData = computed(() => {
  return Object.entries(dailyStats.value)
    .map(([date, stats]) => ({
      date,
      predictions: stats.predictions,
      images: stats.images,
      disease_counts: stats.disease_counts
    }))
    .sort((a, b) => new Date(b.date) - new Date(a.date))
})

const lastUpdateTime = computed(() => {
  if (!statistics.value.last_updated) return '从未更新'
  const date = new Date(statistics.value.last_updated)
  return date.toLocaleString('zh-CN')
})

const fetchStatistics = async () => {
  loading.value = true
  try {
    const response = await getStatistics()
    statistics.value = response.data
    ElMessage.success('统计数据获取成功')
  } catch (error) {
    ElMessage.error('获取统计数据失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

const handleReset = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要重置所有统计数据吗？此操作不可恢复！',
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    resetting.value = true
    await resetStatistics()
    await fetchStatistics()
    ElMessage.success('统计数据已重置')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('重置统计数据失败：' + (error.response?.data?.detail || error.message))
    }
  } finally {
    resetting.value = false
  }
}

const formatDiseaseName = (disease) => {
  return diseaseNames[disease] || disease
}

const getDiseasePercentage = (count) => {
  const total = totalDetections.value
  if (total === 0) return 0
  return Math.round((count / total) * 100)
}

const getDiseaseColor = (disease) => {
  const colors = {
    'blight': '#f56c6c',
    'curl': '#e6a23c',
    'grey mildew': '#909399',
    'healthy': '#67c23a',
    'leaf spot': '#409eff',
    'wilt': '#f56c6c'
  }
  return colors[disease] || '#409eff'
}

const getDiseaseTagType = (disease) => {
  const types = {
    'blight': 'danger',
    'curl': 'warning',
    'grey mildew': 'info',
    'healthy': 'success',
    'leaf spot': 'primary',
    'wilt': 'danger'
  }
  return types[disease] || 'info'
}

const getTimelineType = (index) => {
  if (index === 0) return 'primary'
  if (index === 1) return 'success'
  if (index === 2) return 'warning'
  return 'info'
}

onMounted(() => {
  fetchStatistics()
})
</script>

<style scoped>
.statistics {
  padding: 0;
}

.page-header {
  text-align: center;
  padding: 20px 20px;
  background: linear-gradient(135deg, #2c5aa0 0%, #3a7bd5 100%);
  color: white;
  margin-bottom: 20px;
}

.page-title {
  font-size: 28px;
  margin-bottom: 8px;
  font-weight: 700;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.page-subtitle {
  font-size: 14px;
  opacity: 0.9;
  font-weight: 400;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
}

.stat-card,
.chart-card,
.daily-card {
  margin-bottom: 20px;
  width: 100%;
  transition: none;
}

.disease-chart {
  padding: 10px;
}

.disease-item {
  margin-bottom: 20px;
}

.disease-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.top-diseases {
  padding: 10px;
}

.action-buttons {
  display: flex;
  gap: 15px;
}

:deep(.el-statistic__head) {
  font-size: 14px;
  color: #909399;
}

:deep(.el-statistic__content) {
  font-size: 28px;
  font-weight: bold;
}

:deep(.el-progress-bar__outer) {
  background-color: #f0f2f5;
}

:deep(.el-card) {
  transition: none;
}
</style>
