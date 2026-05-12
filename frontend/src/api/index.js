import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export const predictDisease = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/predict', formData)
}

export const getDiseaseList = () => {
  return api.get('/diseases')
}

export const checkHealth = () => {
  return api.get('/health')
}

export const getModelList = () => {
  return api.get('/model/list')
}

export const getModelInfo = (modelName = 'exp2_sppf') => {
  return api.get('/model/info', { params: { model_name: modelName } })
}

export const getModelTrainingData = (modelName) => {
  return api.get(`/model/${modelName}/training-data`)
}

export const getStatistics = () => {
  return api.get('/statistics')
}

export const getTopDiseases = (limit = 5) => {
  return api.get('/statistics/top-diseases', { params: { limit } })
}

export const resetStatistics = () => {
  return api.post('/statistics/reset')
}

export const getAnnotatedImage = (imagePath) => {
  return api.get(`/annotated-image/${imagePath}`, { responseType: 'blob' })
}

export const getKnowledgeGraph = () => {
  return api.get('/knowledge-graph')
}

export const chatWithLLM = (message, history = []) => {
  return api.post('/chat', { message, history })
}

// 流式聊天接口
export const chatWithLLMStream = (message, history = [], onMessage) => {
  return new Promise((resolve, reject) => {
    const eventSource = new EventSource(`/api/chat/stream?message=${encodeURIComponent(message)}&history=${encodeURIComponent(JSON.stringify(history))}`)
    
    let fullContent = ''
    
    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.error) {
          eventSource.close()
          reject(new Error(data.error))
        } else if (data.done) {
          eventSource.close()
          resolve(fullContent)
        } else if (data.content) {
          fullContent += data.content
          onMessage(data.content, fullContent)
        }
      } catch (e) {
        console.error('Parse error:', e)
      }
    }
    
    eventSource.onerror = (error) => {
      eventSource.close()
      reject(error)
    }
  })
}

// 使用 POST 的流式聊天（更可靠）
export const chatWithLLMStreamPost = async (message, history = [], onChunk) => {
  const startTime = performance.now()
  
  const response = await fetch('/api/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message, history }),
  })

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let fullContent = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    const chunk = decoder.decode(value, { stream: true })
    const lines = chunk.split('\n\n')

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const data = JSON.parse(line.slice(6))
          if (data.error) {
            throw new Error(data.error)
          } else if (data.done) {
            const endTime = performance.now()
            const responseTime = ((endTime - startTime) / 1000).toFixed(2)
            return { content: fullContent, responseTime: parseFloat(responseTime) }
          } else if (data.content) {
            fullContent += data.content
            onChunk(data.content, fullContent)
          }
        } catch (e) {
          console.error('Parse error:', e)
        }
      }
    }
  }

  const endTime = performance.now()
  const responseTime = ((endTime - startTime) / 1000).toFixed(2)
  return { content: fullContent, responseTime: parseFloat(responseTime) }
}

export default api
