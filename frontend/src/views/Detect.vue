<template>
  <div class="detect">
    <div class="page-header">
      <h1 class="page-title">病害智能识别</h1>
      <p class="page-subtitle">上传棉花叶片图片，系统将自动识别病害并提供防治建议</p>
    </div>
    
    <el-row :gutter="24" style="margin-bottom: 24px">
      <el-col :span="8">
        <el-card shadow="hover" class="upload-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><Upload /></el-icon>
              <span class="header-title">上传图片</span>
            </div>
          </template>
          
          <div class="upload-container">
            <el-upload
              v-if="!previewImage"
              class="upload-area"
              drag
              :auto-upload="false"
              :on-change="handleFileChange"
              :show-file-list="false"
              accept="image/*"
            >
              <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
              <div class="el-upload__text">
                拖拽图片到此处或 <em>点击上传</em>
              </div>
              <template #tip>
                <div class="el-upload__tip">
                  支持 jpg/png 图片文件，建议图片清晰度较高
                </div>
              </template>
            </el-upload>

            <div v-else class="preview-container">
              <el-image
                :src="previewImage"
                fit="contain"
                class="preview-image"
                ref="previewImageRef"
                @load="handleImageLoad"
              />
              <!-- 检测框和置信度标签在detection-box中显示 -->
              <div
                v-for="(detection, index) in detectResult?.detections || []"
                :key="index"
                class="detection-box"
                :style="getDetectionBoxStyle(detection.bbox)"
              >
                <div class="detection-box-confidence">
                  {{ (detection.confidence * 100).toFixed(0) }}%
                </div>
                <div class="detection-box-label">
                  {{ formatDiseaseName(detection.disease_cn_name, detection.disease_name) }}
                </div>
              </div>
            </div>

            <div class="upload-actions">
              <el-button type="primary" @click="handleDetect" :loading="detecting">
                <el-icon><Search /></el-icon>
                开始识别
              </el-button>
              <el-button @click="handleReset">
                <el-icon><RefreshLeft /></el-icon>
                重新选择
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="16">
        <!-- 识别完成且有病害结果 -->
        <el-card shadow="hover" v-if="detectResult && detectResult.total_detections > 0" class="detections-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><List /></el-icon>
              <span class="header-title">病害详情</span>
              <div class="time-badges">
                <div class="time-badge inference">
                  <el-icon><Cpu /></el-icon>
                  <span>推理: {{ detectResult.inference_time }}s</span>
                </div>
                <div class="time-badge total">
                  <el-icon><Timer /></el-icon>
                  <span>总响应: {{ detectResult.response_time }}s</span>
                </div>
              </div>
            </div>
          </template>

          <div class="detections-content">
            <div
              v-for="(detection, index) in detectResult.detections"
              :key="index"
              class="detection-item"
            >
              <el-card shadow="hover">
                <div class="detection-header">
                  <el-tag :type="getConfidenceType(detection.confidence)" size="large">
                    {{ formatDiseaseName(detection.disease_cn_name, detection.disease_name) }}
                  </el-tag>
                  <el-progress
                    :percentage="Math.round(detection.confidence * 100)"
                    :color="getProgressColor(detection.confidence)"
                  />
                </div>

                <div class="detection-details">
                  <el-descriptions :column="1" border>
                    <el-descriptions-item label="病害类型">
                      {{ formatDiseaseName(detection.disease_cn_name, detection.disease_name) }}
                    </el-descriptions-item>
                    <el-descriptions-item label="置信度">
                      {{ (detection.confidence * 100).toFixed(2) }}%
                    </el-descriptions-item>
                    <el-descriptions-item label="病害描述">
                      {{ detection.description }}
                    </el-descriptions-item>
                    <el-descriptions-item label="防治建议">
                      <div class="treatment-text">{{ detection.treatment }}</div>
                    </el-descriptions-item>
                  </el-descriptions>
                </div>
              </el-card>
            </div>
          </div>
        </el-card>
        
        <!-- 识别完成但未检测到病害 -->
        <el-card shadow="hover" v-else-if="detectResult && detectResult.total_detections === 0" class="result-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><DataAnalysis /></el-icon>
              <span class="header-title">识别结果</span>
            </div>
          </template>

          <div class="no-detection-result">
            <el-result
              icon="info"
              title="未检测到病害"
              sub-title="系统未能在图片中识别到棉花病害"
            >
              <template #extra>
                <div class="suggestions">
                  <p>建议：</p>
                  <ul>
                    <li>请确保上传的图片清晰，叶片特征明显</li>
                    <li>检查图片是否包含棉花叶片主体</li>
                    <li>尝试上传其他角度或光照条件下的图片</li>
                    <li>如叶片健康无病害，系统将无法识别</li>
                  </ul>
                </div>
                <el-button type="primary" @click="handleReset">
                  <el-icon><RefreshLeft /></el-icon>
                  重新上传图片
                </el-button>
              </template>
            </el-result>
          </div>
        </el-card>
        
        <!-- 未进行识别 -->
        <el-card v-else shadow="hover" class="result-card">
          <template #header>
            <div class="card-header">
              <el-icon class="header-icon"><DataAnalysis /></el-icon>
              <span class="header-title">识别结果</span>
            </div>
          </template>

          <div class="no-result">
            <el-empty description="请先上传图片并点击开始识别">
              <el-icon class="empty-icon"><Picture /></el-icon>
            </el-empty>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, UploadFilled, Search, RefreshLeft, List, DataAnalysis, Picture, Check, Timer, Cpu } from '@element-plus/icons-vue'
import { predictDisease } from '@/api'

const previewImage = ref('')
const selectedFile = ref(null)
const detecting = ref(false)
const detectResult = ref(null)
const previewImageRef = ref(null)

const handleFileChange = (file) => {
  if (!file.raw.type.startsWith('image/')) {
    ElMessage.error('请上传图片文件')
    return
  }

  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(file.raw)
  selectedFile.value = file.raw
  
  // 清除上一次的检测结果
  detectResult.value = null
}

const handleDetect = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  detecting.value = true
  detectResult.value = null

  try {
    const result = await predictDisease(selectedFile.value)
    detectResult.value = result
    
    ElMessage.success('识别完成！')
  } catch (error) {
    ElMessage.error('识别失败：' + (error.response?.data?.detail || error.message))
  } finally {
    detecting.value = false
  }
}

const handleReset = () => {
  previewImage.value = ''
  selectedFile.value = null
  detectResult.value = null
}

const getDetectionBoxStyle = (bbox) => {
  if (!previewImageRef.value) {
    return {}
  }
  
  const imageElement = previewImageRef.value.$el
  if (!imageElement) {
    return {}
  }
  
  const container = imageElement.parentElement
  
  // 获取图片的实际尺寸和位置
  const imageNaturalWidth = imageElement.naturalWidth || 640
  const imageNaturalHeight = imageElement.naturalHeight || 640
  
  const containerWidth = container.clientWidth
  const containerHeight = container.clientHeight
  
  // 计算图片在容器中的显示尺寸
  let imageDisplayWidth, imageDisplayHeight
  const containerAspectRatio = containerWidth / containerHeight
  const imageAspectRatio = imageNaturalWidth / imageNaturalHeight
  
  if (imageAspectRatio > containerAspectRatio) {
    // 图片比容器更宽
    imageDisplayWidth = containerWidth
    imageDisplayHeight = containerWidth / imageAspectRatio
  } else {
    // 图片比容器更高
    imageDisplayHeight = containerHeight
    imageDisplayWidth = containerHeight * imageAspectRatio
  }
  
  // 计算图片在容器中的居中偏移
  const offsetX = (containerWidth - imageDisplayWidth) / 2
  const offsetY = (containerHeight - imageDisplayHeight) / 2
  
  // 计算缩放比例
  const scaleX = imageDisplayWidth / 640
  const scaleY = imageDisplayHeight / 640
  
  return {
    left: `${(bbox.x1 * scaleX) + offsetX}px`,
    top: `${(bbox.y1 * scaleY) + offsetY}px`,
    width: `${(bbox.x2 - bbox.x1) * scaleX}px`,
    height: `${(bbox.y2 - bbox.y1) * scaleY}px`
  }
}

const handleImageLoad = () => {
  if (detectResult.value) {
    nextTick(() => {
      console.log('Image loaded, detection boxes should be updated')
    })
  }
}

const formatDiseaseName = (cnName, enName) => {
  return cnName || enName
}

const getConfidenceType = (confidence) => {
  if (confidence >= 0.8) return 'success'
  if (confidence >= 0.6) return 'warning'
  return 'danger'
}

const getProgressColor = (confidence) => {
  if (confidence >= 0.8) return '#67c23a'
  if (confidence >= 0.6) return '#e6a23c'
  return '#f56c6c'
}
</script>

<style scoped>
.detect {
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
  gap: 12px;
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
  flex-wrap: wrap;
}

.time-badges {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}

.time-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 14px;
  font-size: 12px;
  font-weight: 500;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
}

.time-badge.inference {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.time-badge.total {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.time-badge .el-icon {
  font-size: 13px;
}

.header-icon {
  font-size: 20px;
  color: #3a7bd5;
}

.header-title {
  font-weight: 600;
}

.upload-card,
.result-card {
  border-radius: 12px;
  border: 1px solid #e8e8e8;
  transition: none;
  width: 100%;
  height: 450px;
}

.detections-card {
  border-radius: 12px;
  border: 1px solid #e8e8e8;
  transition: none;
  width: 100%;
  min-height: 450px;
  max-height: 900px;
  overflow-y: auto;
}

.upload-card:hover,
.result-card:hover,
.detections-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  transform: none;
}

:deep(.el-card) {
  transition: none;
  display: flex;
  flex-direction: column;
  height: 100%;
}

:deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0;
  margin: 0;
  box-sizing: border-box;
}

:deep(.el-card__header) {
  padding: 16px;
  box-sizing: border-box;
}

.no-result {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
  border-radius: 8px;
  margin: 16px;
}

.detections-content {
  flex: 1;
  min-height: 0;
  padding: 16px;
  overflow-y: auto;
  margin: 0 16px 16px 16px;
}

.upload-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.upload-area {
  width: 100%;
  max-width: 100%;
  height: 200px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
  border: 2px dashed #d9d9d9;
  transition: all 0.3s ease;
  box-sizing: border-box;
}

.upload-area:hover {
  border-color: #3a7bd5;
  background: #f0f7ff;
}

.preview-container {
  width: 100%;
  height: 200px;
  border-radius: 8px;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid #e8e8e8;
  position: relative;
  overflow: visible;
}

.el-icon--upload {
  font-size: 48px;
  color: #3a7bd5;
  margin-bottom: 12px;
  opacity: 0.8;
}

.el-upload__text {
  font-size: 14px;
  color: #5a6c7d;
  text-align: center;
  padding: 0 16px;
}

.el-upload__tip {
  font-size: 12px;
  color: #8c98a8;
  margin-top: 8px;
  text-align: center;
}

.preview-container {
  width: 50%;
  height: 200px;
  border-radius: 8px;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid #e8e8e8;
  position: relative;
  align-self: center;
  overflow: visible;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  border-radius: 8px;
}

.detection-info-preview {
  position: absolute;
  bottom: 12px;
  left: 12px;
  right: 12px;
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  z-index: 10;
}

.detection-info-preview .info-item {
  background: rgba(255, 255, 255, 0.9);
  padding: 6px 12px;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.detection-info-preview .detection-count {
  background: rgba(103, 194, 58, 0.9);
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.detection-box {
  position: absolute;
  border: 3px solid #9c27b0;
  border-radius: 6px;
  background: rgba(156, 39, 176, 0.3);
  pointer-events: none;
  z-index: 5;
  box-shadow: 0 0 0 2px rgba(156, 39, 176, 0.5);
}

.detection-box-label {
  position: absolute;
  top: 4px;
  right: 4px;
  background: rgba(156, 39, 176, 0.9);
  color: white;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.3);
  z-index: 10;
  max-width: calc(100% - 8px);
  overflow: hidden;
  text-overflow: ellipsis;
}

.detection-box-confidence {
  position: absolute;
  top: 8px;
  left: 8px;
  background: #9c27b0;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
  z-index: 10;
}

.upload-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 16px;
}

.upload-actions .el-button {
  padding: 12px 24px;
  font-size: 16px;
  border-radius: 8px;
}

.no-result {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
  border-radius: 8px;
}

.empty-icon {
  font-size: 80px;
  color: #c0c4cc;
}

.no-detection-result {
  padding: 40px 20px;
}

.no-detection-result .suggestions {
  text-align: left;
  background: #f5f7fa;
  padding: 20px 24px;
  border-radius: 8px;
  margin-bottom: 24px;
  max-width: 400px;
}

.no-detection-result .suggestions p {
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  font-size: 15px;
}

.no-detection-result .suggestions ul {
  margin: 0;
  padding-left: 20px;
  color: #606266;
  line-height: 2;
  font-size: 14px;
}

.no-detection-result .suggestions li {
  margin-bottom: 4px;
}

.result-content {
  padding: 16px;
}

.annotated-image-container {
  margin-bottom: 24px;
}

.annotated-image-wrapper {
  position: relative;
  width: 100%;
  max-width: 400px;
  height: 300px;
  border-radius: 8px;
  overflow: hidden;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid #e8e8e8;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.annotated-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  border-radius: 8px;
}

.success-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(103, 194, 58, 0.9);
  color: white;
  padding: 8px 16px;
  border-radius: 20px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  z-index: 10;
}

.success-icon {
  font-size: 16px;
}

.success-text {
  font-size: 14px;
}

.detection-info {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #5a6c7d;
}

.detection-count {
  flex-shrink: 0;
}

.success-info {
  margin-bottom: 24px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e8e8e8;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.success-info :deep(.el-result) {
  width: 100%;
  text-align: center;
}

.success-info :deep(.el-result__title) {
  font-size: 18px;
  margin-bottom: 8px;
}

.success-info :deep(.el-result__sub-title) {
  font-size: 14px;
  margin-bottom: 12px;
}

.success-info :deep(.el-result__extra) {
  margin-top: 12px;
}

.detection-item {
  margin-bottom: 20px;
}

.detection-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  gap: 16px;
}

.detection-header .el-tag {
  font-size: 14px;
  font-weight: 600;
  padding: 8px 16px;
}

.detection-header .el-progress {
  flex: 1;
  max-width: 200px;
}

.detection-details {
  margin-top: 16px;
}

.treatment-text {
  line-height: 1.6;
  color: #5a6c7d;
}

.detection-item .el-card {
  border-radius: 8px;
  border: 1px solid #e8e8e8;
  transition: all 0.3s ease;
}

.detection-item .el-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.detections-card {
  border-radius: 12px;
  border: 1px solid #e8e8e8;
  transition: none;
  width: 100%;
}

.detections-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  transform: none;
}

.detections-content {
  padding: 16px;
}

@media (max-width: 1200px) {
  .el-col {
    flex: 0 0 100% !important;
    max-width: 100% !important;
  }
}

@media (max-width: 768px) {
  .page-title {
    font-size: 28px;
  }
  
  .page-subtitle {
    font-size: 16px;
  }
  
  .detection-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .detection-header .el-progress {
    max-width: 100%;
    width: 100%;
  }
  
  .upload-actions {
    flex-direction: column;
    gap: 12px;
  }
  
  .upload-actions .el-button {
    width: 100%;
  }
  
  .upload-card,
  .result-card {
    margin-bottom: 24px;
  }
}
</style>
