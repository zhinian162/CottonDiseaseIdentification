# 内蒙古棉田棉花病害智能识别系统 - 前端

## 项目简介

基于 Vue3 + Element Plus 开发的棉花病害智能识别系统前端，提供友好的用户界面，支持图片上传、病害识别、防治建议展示等功能。

## 技术栈

- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Element Plus** - 基于 Vue 3 的组件库
- **Vue Router** - Vue.js 官方路由
- **Axios** - HTTP 客户端

## 项目结构

```
frontend/
├── index.html              # HTML 入口文件
├── package.json            # 项目依赖配置
├── vite.config.js          # Vite 配置文件
└── src/
    ├── main.js             # 应用入口
    ├── App.vue             # 根组件
    ├── api/
    │   └── index.js        # API 请求模块
    ├── router/
    │   └── index.js        # 路由配置
    └── views/
        ├── Home.vue        # 首页
        ├── Detect.vue      # 病害识别页面
        └── Diseases.vue   # 病害知识页面
```

## 功能模块

### 1. 首页 (Home)
- 系统介绍和统计数据展示
- 功能特点展示
- 支持的病害类型预览

### 2. 病害识别 (Detect)
- 图片上传（支持拖拽上传）
- 图片预览
- 病害识别
- 识别结果展示
- 防治建议展示

### 3. 病害知识 (Diseases)
- 病害列表展示
- 病害详情查看
- 防治建议详情

## 安装依赖

```bash
cd frontend
npm install
```

## 开发运行

```bash
npm run dev
```

前端服务将在 `http://localhost:5173` 启动

## 生产构建

```bash
npm run build
```

构建产物将输出到 `dist` 目录

## API 接口

前端通过代理访问后端 API，配置在 `vite.config.js` 中：

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
    rewrite: (path) => path.replace(/^\/api/, '')
  }
}
```

### 可用接口

- `GET /` - 系统信息
- `GET /health` - 健康检查
- `POST /predict` - 病害识别
- `GET /diseases` - 获取病害列表

## 使用说明

### 1. 启动后端服务

在项目根目录启动 FastAPI 后端：

```bash
cd CottonDiseaseIdentification
uvicorn api.main:app --reload --port 8000
```

### 2. 启动前端服务

在 `frontend` 目录启动前端：

```bash
cd frontend
npm run dev
```

### 3. 访问系统

在浏览器中打开 `http://localhost:5173`

## 系统特点

1. **响应式设计** - 支持桌面端和移动端
2. **美观界面** - 基于 Element Plus 组件库
3. **快速识别** - 基于 YOLOv11 算法
4. **专业建议** - 提供详细的防治建议
5. **用户友好** - 简单易用的操作界面

## 支持的病害类型

- 枯萎病 (blight)
- 卷叶病 (curl)
- 灰霉病 (grey mildew)
- 健康 (healthy)
- 叶斑病 (leaf spot)
- 青枯病 (wilt)

## 开发说明

### 添加新页面

1. 在 `src/views/` 目录创建新的 Vue 组件
2. 在 `src/router/index.js` 中添加路由配置
3. 在导航菜单中添加入口

### 修改 API 接口

在 `src/api/index.js` 中修改或添加 API 请求函数

### 自定义样式

在各个 Vue 组件的 `<style scoped>` 中添加自定义样式

## 常见问题

### 1. 跨域问题

前端已配置代理，无需额外处理跨域问题。

### 2. 图片上传失败

确保：
- 后端服务正常运行
- 上传的是图片文件（jpg/png）
- 文件大小在合理范围内

### 3. 识别结果不准确

确保：
- 上传的图片清晰度足够
- 图片中包含完整的棉花叶片
- 光照条件良好

## 后续优化

- [ ] 添加用户登录功能
- [ ] 添加历史记录功能
- [ ] 添加数据统计图表
- [ ] 优化移动端体验
- [ ] 添加批量识别功能

## 技术支持

如有问题，请联系开发团队或查看项目文档。
