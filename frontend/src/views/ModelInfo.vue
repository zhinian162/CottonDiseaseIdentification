<template>
  <div class="model-info">
    <div class="page-header">
      <h1 class="page-title">模型信息与性能</h1>
      <p class="page-subtitle">查看YOLOv11s模型的训练配置、性能指标和实时状态</p>
      <div class="model-selector">
        <el-select v-model="selectedModel" placeholder="选择模型" @change="handleModelChange" size="large" style="width: 280px;">
          <el-option
            v-for="model in modelList"
            :key="model.key"
            :label="model.name"
            :value="model.key"
            :disabled="!model.exists"
          >
            <span>{{ model.name }}</span>
            <el-tag v-if="!model.exists" size="small" type="danger" style="margin-left: 8px;">未找到</el-tag>
            <el-tag v-else-if="model.key === 'exp2_sppf'" size="small" type="success" style="margin-left: 8px;">最佳</el-tag>
          </el-option>
        </el-select>
      </div>
    </div>
    
    <el-row :gutter="24">
      <el-col :span="24">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><InfoFilled /></el-icon>
              <span class="header-title">模型基本信息</span>
              <div v-if="modelInfo?.response_time" class="response-time-badge">
                <el-icon><Timer /></el-icon>
                <span>接口响应: {{ modelInfo.response_time }}s</span>
              </div>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="modelInfo" class="info-content">
            <el-descriptions :column="3" border>
              <el-descriptions-item label="模型名称">
                <el-tag type="primary">{{ modelInfo.model_name }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="模型路径">
                <el-text size="small" type="info" :title="modelInfo.model_path">{{ formatModelPath(modelInfo.model_path) }}</el-text>
              </el-descriptions-item>
              <el-descriptions-item label="模型状态">
                <el-tag :type="modelInfo.model_exists ? 'success' : 'danger'">
                  {{ modelInfo.model_exists ? '已加载' : '未加载' }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>

            <el-divider content-position="left">训练过程可视化</el-divider>
            
            <el-tabs v-model="activeChartTab" type="border-card" @tab-click="handleChartTabChange">
              <el-tab-pane label="训练损失" name="loss">
                <div ref="lossChartRef" class="echarts-container"></div>
              </el-tab-pane>
              <el-tab-pane label="性能指标" name="metrics">
                <div ref="metricsChartRef" class="echarts-container"></div>
              </el-tab-pane>
            </el-tabs>
          </div>

          <el-empty v-else description="暂无模型信息" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="24">
      <el-col :span="24">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <div class="card-header">
              <el-icon><Setting /></el-icon>
              <span>训练配置</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="modelInfo?.training_config" class="config-content">
            <el-descriptions :column="4" border>
              <el-descriptions-item label="训练轮次">
                <el-tag>{{ modelInfo.training_config.epochs }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="批次大小">
                <el-tag>{{ modelInfo.training_config.batch_size }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="图像尺寸">
                <el-tag>{{ modelInfo.training_config.image_size }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="优化器">
                <el-tag type="info">{{ modelInfo.training_config.optimizer }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="设备">
                <el-tag type="warning">{{ modelInfo.training_config.device }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="缓存模式">
                <el-tag type="info">{{ modelInfo.training_config.cache }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="工作进程">
                <el-tag>{{ modelInfo.training_config.workers }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="学习率">
                <el-tag type="success">{{ modelInfo.training_config.learning_rate }}</el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <el-empty v-else description="暂无训练配置" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top: 24px">
      <el-col :span="24">
        <el-card shadow="hover" class="metrics-card">
          <template #header>
            <div class="card-header">
              <el-icon><DataLine /></el-icon>
              <span>训练损失</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="modelInfo?.training_metrics" class="metrics-content">
            <el-divider content-position="left">训练损失</el-divider>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="边界框损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.train_loss.box_loss)" :color="getLossColor(modelInfo.training_metrics.train_loss.box_loss)" />
              </el-descriptions-item>
              <el-descriptions-item label="分类损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.train_loss.cls_loss)" :color="getLossColor(modelInfo.training_metrics.train_loss.cls_loss)" />
              </el-descriptions-item>
              <el-descriptions-item label="分布焦点损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.train_loss.dfl_loss)" :color="getLossColor(modelInfo.training_metrics.train_loss.dfl_loss)" />
              </el-descriptions-item>
            </el-descriptions>

            <el-divider content-position="left">验证损失</el-divider>
            <el-descriptions :column="1" border>
              <el-descriptions-item label="边界框损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.val_loss.box_loss)" :color="getLossColor(modelInfo.training_metrics.val_loss.box_loss)" />
              </el-descriptions-item>
              <el-descriptions-item label="分类损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.val_loss.cls_loss)" :color="getLossColor(modelInfo.training_metrics.val_loss.cls_loss)" />
              </el-descriptions-item>
              <el-descriptions-item label="分布焦点损失">
                <el-progress :percentage="getLossPercentage(modelInfo.training_metrics.val_loss.dfl_loss)" :color="getLossColor(modelInfo.training_metrics.val_loss.dfl_loss)" />
              </el-descriptions-item>
            </el-descriptions>

            <el-divider content-position="left">训练概览</el-divider>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="总训练轮次">
                <el-tag type="primary">{{ modelInfo.training_metrics.total_epochs }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="总训练时间">
                <el-tag type="info">{{ modelInfo.training_metrics.total_time }}s</el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <el-empty v-else description="暂无训练指标" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top: 24px">
      <el-col :span="24">
        <el-card shadow="hover" class="metrics-card">
          <template #header>
            <div class="card-header">
              <el-icon><TrendCharts /></el-icon>
              <span>性能指标</span>
            </div>
          </template>

          <el-skeleton v-if="loading" :rows="5" animated />

          <div v-else-if="modelInfo?.final_metrics" class="performance-content">
            <el-row :gutter="20">
              <el-col :span="6">
                <el-statistic title="精确率" :value="modelInfo.final_metrics.precision * 100" :precision="2" suffix="%">
                  <template #prefix>
                    <el-icon color="#67c23a"><CircleCheck /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
              <el-col :span="6">
                <el-statistic title="召回率" :value="modelInfo.final_metrics.recall * 100" :precision="2" suffix="%">
                  <template #prefix>
                    <el-icon color="#409eff"><CircleCheck /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
              <el-col :span="6">
                <el-statistic title="mAP@0.5" :value="modelInfo.final_metrics.mAP50 * 100" :precision="2" suffix="%">
                  <template #prefix>
                    <el-icon color="#e6a23c"><CircleCheck /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
              <el-col :span="6">
                <el-statistic title="mAP@0.5:0.95" :value="modelInfo.final_metrics['mAP50-95'] * 100" :precision="2" suffix="%">
                  <template #prefix>
                    <el-icon color="#f56c6c"><CircleCheck /></el-icon>
                  </template>
                </el-statistic>
              </el-col>
            </el-row>

            <el-divider />

            <el-alert
              :title="getPerformanceTitle()"
              :type="getPerformanceType()"
              :description="getPerformanceDescription()"
              :closable="false"
              show-icon
              :effect="'light'"
            />

            <el-divider />

            <el-collapse>
              <el-collapse-item title="性能指标说明" name="1">
                <el-descriptions :column="1" border size="small">
                  <el-descriptions-item label="精确率">
                    预测为正例的样本中，真正为正例的比例。值越高表示模型预测的准确性越高，误报越少。
                  </el-descriptions-item>
                  <el-descriptions-item label="召回率">
                    真实为正例的样本中，被正确预测为正例的比例。值越高表示模型能找到更多的正例，漏报越少。
                  </el-descriptions-item>
                  <el-descriptions-item label="mAP@0.5">
                    在 IoU 阈值为 0.5 时的平均精度均值。衡量模型在较宽松的检测标准下的整体性能。
                  </el-descriptions-item>
                  <el-descriptions-item label="mAP@0.5:0.95">
                    在 IoU 阈值从 0.5 到 0.95（步长 0.05）时的平均精度均值。这是更严格的指标，综合评估模型在不同检测标准下的性能。
                  </el-descriptions-item>
                </el-descriptions>
              </el-collapse-item>
            </el-collapse>
          </div>

          <el-empty v-else description="暂无性能指标" />
        </el-card>
      </el-col>
    </el-row>

    <el-row style="margin-top: 20px">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Refresh /></el-icon>
              <span>操作</span>
            </div>
          </template>

          <div class="action-buttons">
            <el-button type="primary" @click="fetchModelInfo" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新信息
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { InfoFilled, Setting, DataLine, TrendCharts, CircleCheck, Refresh, Timer } from '@element-plus/icons-vue'
import { getModelInfo, getModelList, getModelTrainingData } from '@/api'
import * as echarts from 'echarts'

const loading = ref(false)
const modelInfo = ref(null)
const modelList = ref([])
const selectedModel = ref('exp2_sppf')
const activeChartTab = ref('loss')
const lossChartRef = ref(null)
const metricsChartRef = ref(null)
let lossChart = null
let metricsChart = null
let trainingData = null

const fetchModelList = async () => {
  try {
    const response = await getModelList()
    modelList.value = response.data
  } catch (error) {
    ElMessage.error('获取模型列表失败：' + (error.response?.data?.detail || error.message))
  }
}

const fetchModelInfo = async (modelName = 'exp2_sppf') => {
  loading.value = true
  try {
    const response = await getModelInfo(modelName)
    modelInfo.value = response.data
    await fetchTrainingData(modelName)
    ElMessage.success('模型信息获取成功')
  } catch (error) {
    ElMessage.error('获取模型信息失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

const fetchTrainingData = async (modelName) => {
  try {
    const response = await getModelTrainingData(modelName)
    trainingData = response.data
    
    await nextTick()
    await nextTick()
    await nextTick()
    
    setTimeout(() => {
      if (activeChartTab.value === 'loss') {
        renderLossChart()
      } else {
        renderMetricsChart()
      }
    }, 200)
  } catch (error) {
    ElMessage.error('获取训练数据失败：' + (error.response?.data?.detail || error.message))
  }
}

const handleModelChange = (modelName) => {
  fetchModelInfo(modelName)
}

const handleChartTabChange = (tab) => {
  nextTick(() => {
    if (tab.props.name === 'loss') {
      renderLossChart()
    } else {
      renderMetricsChart()
    }
  })
}

const renderLossChart = () => {
  if (!lossChartRef.value || !trainingData) return
  
  if (lossChart) {
    lossChart.dispose()
    lossChart = null
  }
  
  lossChart = echarts.init(lossChartRef.value)
  
  const epochs = trainingData.epochs
  const option = {
    title: {
      text: '训练损失曲线',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    legend: {
      data: ['训练-Box Loss', '训练-Class Loss', '训练-DFL Loss', '验证-Box Loss', '验证-Class Loss', '验证-DFL Loss'],
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    toolbox: {
      feature: {
        dataZoom: { yAxisIndex: 'none' },
        restore: {},
        saveAsImage: {}
      },
      right: 20
    },
    xAxis: {
      type: 'category',
      name: 'Epoch',
      data: epochs,
      axisLine: { lineStyle: { color: '#666' } }
    },
    yAxis: {
      type: 'value',
      name: 'Loss',
      axisLine: { lineStyle: { color: '#666' } },
      splitLine: { lineStyle: { type: 'dashed' } }
    },
    series: [
      {
        name: '训练-Box Loss',
        type: 'line',
        data: trainingData.train_loss.box_loss,
        smooth: true,
        itemStyle: { color: '#5470c6' }
      },
      {
        name: '训练-Class Loss',
        type: 'line',
        data: trainingData.train_loss.cls_loss,
        smooth: true,
        itemStyle: { color: '#91cc75' }
      },
      {
        name: '训练-DFL Loss',
        type: 'line',
        data: trainingData.train_loss.dfl_loss,
        smooth: true,
        itemStyle: { color: '#fac858' }
      },
      {
        name: '验证-Box Loss',
        type: 'line',
        data: trainingData.val_loss.box_loss,
        smooth: true,
        itemStyle: { color: '#ee6666' },
        lineStyle: { type: 'dashed' }
      },
      {
        name: '验证-Class Loss',
        type: 'line',
        data: trainingData.val_loss.cls_loss,
        smooth: true,
        itemStyle: { color: '#73c0de' },
        lineStyle: { type: 'dashed' }
      },
      {
        name: '验证-DFL Loss',
        type: 'line',
        data: trainingData.val_loss.dfl_loss,
        smooth: true,
        itemStyle: { color: '#3ba272' },
        lineStyle: { type: 'dashed' }
      }
    ]
  }
  
  lossChart.setOption(option, true)
}

const renderMetricsChart = () => {
  if (!metricsChartRef.value || !trainingData) return
  
  if (metricsChart) {
    metricsChart.dispose()
    metricsChart = null
  }
  
  metricsChart = echarts.init(metricsChartRef.value)
  
  const epochs = trainingData.epochs
  const option = {
    title: {
      text: '性能指标曲线',
      left: 'center',
      textStyle: { fontSize: 16, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: function(params) {
        let result = `Epoch ${params[0].name}<br/>`
        params.forEach(item => {
          result += `${item.marker} ${item.seriesName}: ${(item.value * 100).toFixed(2)}%<br/>`
        })
        return result
      }
    },
    legend: {
      data: ['Precision', 'Recall', 'mAP50', 'mAP50-95'],
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    toolbox: {
      feature: {
        dataZoom: { yAxisIndex: 'none' },
        restore: {},
        saveAsImage: {}
      },
      right: 20
    },
    xAxis: {
      type: 'category',
      name: 'Epoch',
      data: epochs,
      axisLine: { lineStyle: { color: '#666' } }
    },
    yAxis: {
      type: 'value',
      name: 'Score',
      min: 0,
      max: 1,
      axisLabel: {
        formatter: function(value) {
          return (value * 100).toFixed(0) + '%'
        }
      },
      axisLine: { lineStyle: { color: '#666' } },
      splitLine: { lineStyle: { type: 'dashed' } }
    },
    series: [
      {
        name: 'Precision',
        type: 'line',
        data: trainingData.metrics.precision,
        smooth: true,
        itemStyle: { color: '#5470c6' }
      },
      {
        name: 'Recall',
        type: 'line',
        data: trainingData.metrics.recall,
        smooth: true,
        itemStyle: { color: '#91cc75' }
      },
      {
        name: 'mAP50',
        type: 'line',
        data: trainingData.metrics.mAP50,
        smooth: true,
        itemStyle: { color: '#fac858' }
      },
      {
        name: 'mAP50-95',
        type: 'line',
        data: trainingData.metrics.mAP50_95,
        smooth: true,
        itemStyle: { color: '#ee6666' }
      }
    ]
  }
  
  metricsChart.setOption(option, true)
}

const getLossPercentage = (loss) => {
  return Math.min(Math.round(loss * 100), 100)
}

const getLossColor = (loss) => {
  if (loss < 0.5) return '#67c23a'
  if (loss < 1.0) return '#e6a23c'
  return '#f56c6c'
}

const getPerformanceTitle = () => {
  if (!modelInfo.value?.final_metrics) return ''
  
  const { precision, recall, mAP50, 'mAP50-95': mAP50_95 } = modelInfo.value.final_metrics
  const avg = (precision + recall + mAP50 + mAP50_95) / 4
  
  if (avg >= 0.8) return '性能评估：优秀'
  if (avg >= 0.6) return '性能评估：良好'
  if (avg >= 0.4) return '性能评估：一般'
  return '性能评估：较差'
}

const getPerformanceType = () => {
  if (!modelInfo.value?.final_metrics) return 'info'
  
  const { precision, recall, mAP50, 'mAP50-95': mAP50_95 } = modelInfo.value.final_metrics
  const avg = (precision + recall + mAP50 + mAP50_95) / 4
  
  if (avg >= 0.8) return 'success'
  if (avg >= 0.6) return 'primary'
  if (avg >= 0.4) return 'warning'
  return 'danger'
}

const getPerformanceDescription = () => {
  if (!modelInfo.value?.final_metrics) return ''
  
  const { precision, recall, mAP50, 'mAP50-95': mAP50_95 } = modelInfo.value.final_metrics
  const avg = (precision + recall + mAP50 + mAP50_95) / 4
  
  if (avg >= 0.8) return '模型性能优秀，适合生产环境部署'
  if (avg >= 0.6) return '模型性能良好，可用于实际应用'
  if (avg >= 0.4) return '模型性能一般，建议继续优化'
  return '模型性能较差，需要重新训练或调整参数'
}

const formatModelPath = (path) => {
  if (!path) return ''
  const parts = path.split(/[/\\]/)
  if (parts.length <= 2) return path
  return '.../' + parts.slice(-2).join('/')
}

onMounted(() => {
  fetchModelList()
  fetchModelInfo()
  
  window.addEventListener('resize', () => {
    lossChart?.resize()
    metricsChart?.resize()
  })
})
</script>

<style scoped>
.model-info {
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
  margin-bottom: 12px;
}

.model-selector {
  display: flex;
  justify-content: center;
  margin-top: 12px;
}

.info-card,
.metrics-card {
  border-radius: 12px;
  border: 1px solid #e8e8e8;
  transition: none;
  margin-bottom: 24px;
  width: 100%;
  overflow: hidden;
}

.info-card:hover,
.metrics-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1) !important;
  transform: none;
}

:deep(.el-card) {
  transition: none;
}

:deep(.el-card__body) {
  padding: 20px;
  overflow-x: hidden;
}

.info-content,
.config-content,
.metrics-content,
.performance-content {
  width: 100%;
  overflow-x: hidden;
}

.info-content :deep(.el-descriptions),
.config-content :deep(.el-descriptions) {
  width: 100%;
  table-layout: fixed;
}

.info-content :deep(.el-descriptions__label),
.config-content :deep(.el-descriptions__label),
.info-content :deep(.el-descriptions__content),
.config-content :deep(.el-descriptions__content) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.performance-content :deep(.el-row) {
  overflow-x: hidden;
}

.performance-content :deep(.el-col) {
  overflow: hidden;
}

.performance-content :deep(.el-statistic) {
  width: 100%;
}

.performance-content :deep(.el-statistic__content) {
  font-size: 24px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.performance-content :deep(.el-collapse) {
  overflow-x: hidden;
}

.performance-content :deep(.el-collapse-item__wrap) {
  overflow-x: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
  flex-wrap: wrap;
}

.response-time-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 14px;
  font-size: 12px;
  font-weight: 500;
  margin-left: auto;
  box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
}

.response-time-badge .el-icon {
  font-size: 13px;
}

.header-icon {
  font-size: 20px;
  color: #3a7bd5;
}

.header-title {
  font-weight: 600;
}

.info-content,
.config-content,
.metrics-content,
.performance-content {
  padding: 16px;
}

.echarts-container {
  width: 100%;
  height: 450px;
  padding: 10px;
}

:deep(.el-tabs__content) {
  padding: 20px;
}

:deep(.el-tabs--border-card) {
  border: 1px solid #e8e8e8;
  box-shadow: none;
}

.performance-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.performance-item {
  text-align: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.performance-item:hover {
  background: #e9ecef;
  transform: translateY(-2px);
}

.performance-value {
  font-size: 28px;
  font-weight: 700;
  color: #2c3e50;
  margin: 8px 0;
}

.performance-label {
  font-size: 14px;
  color: #5a6c7d;
  font-weight: 500;
}

.performance-description {
  margin-top: 16px;
  padding: 12px;
  background: #e3f2fd;
  border-radius: 6px;
  border-left: 4px solid #3a7bd5;
}

.action-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
  padding: 20px;
}

.action-buttons .el-button {
  padding: 12px 24px;
  font-size: 16px;
  border-radius: 8px;
}

:deep(.el-statistic__head) {
  font-size: 16px;
  color: #5a6c7d;
  font-weight: 500;
}

:deep(.el-statistic__content) {
  font-size: 28px;
  font-weight: 700;
  color: #2c3e50;
}

:deep(.el-statistic__prefix) {
  margin-right: 8px;
}

:deep(.el-progress-bar__outer) {
  background-color: #f0f2f5;
  border-radius: 4px;
}

:deep(.el-descriptions__label) {
  font-weight: 600;
  color: #2c3e50;
}

:deep(.el-descriptions__content) {
  color: #5a6c7d;
}

@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }
  
  .page-subtitle {
    font-size: 16px;
  }
  
  .performance-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .performance-item {
    padding: 16px;
  }
  
  .performance-value {
    font-size: 24px;
  }
  
  .action-buttons {
    flex-direction: column;
    gap: 12px;
  }
  
  .action-buttons .el-button {
    width: 100%;
  }
}
</style>
