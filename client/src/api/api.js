import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Fetch latest live data (sensors + predictions history)
export const fetchLiveData = async () => {
  try {
    const response = await apiClient.get('/live-data');
    return response.data;
  } catch (error) {
    console.error('Error fetching live data:', error);
    throw error;
  }
};

// Original health check
export const checkHealth = async () => {
  try {
    const response = await apiClient.get('/health');
    return response.data;
  } catch (error) {
    console.error('API Health check failed:', error);
    throw error;
  }
};

// Predict from manual inputs + local image
export const predictWithImage = async (imageFile, sensorData) => {
  try {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('temperature', sensorData.temperature);
    formData.append('humidity', sensorData.humidity);
    formData.append('current', sensorData.current);
    formData.append('vibration', sensorData.vibration ? 1 : 0);

    const response = await axios.post(`${API_BASE_URL}/predict-with-image`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Error predicting with image:', error);
    throw error;
  }
};

// Legacy support (mapped to FastAPI endpoints)
export const fetchRecords = async (limit = 20) => {
  try {
    const data = await fetchLiveData();
    const history = data.detection_history || [];
    return { 
      data: history.slice(0, limit).map(item => ({
        ...item,
        status: item.label ? item.label.toLowerCase() : 'normal',
        faultProbability: item.fault_probability,
        _id: item.timestamp + Math.random(), // Add temp ID for React keys
      }))
    };
  } catch (error) {
    console.error('Error in fetchRecords:', error);
    return { data: [] };
  }
};

export const fetchStats = async () => {
  try {
    const data = await fetchLiveData();
    const history = data.detection_history || [];
    return {
      total: history.length,
      byStatus: {
        normal: history.filter(h => h.label === 'NORMAL').length,
        warning: history.filter(h => h.label === 'WARNING').length,
        fault: history.filter(h => h.label === 'FAULT').length,
      },
      averageConfidence: history.length > 0 
        ? history.reduce((acc, h) => acc + h.confidence, 0) / history.length 
        : 0
    };
  } catch (error) {
    console.error('Error in fetchStats:', error);
    return { total: 0, byStatus: { normal: 0, warning: 0, fault: 0 }, averageConfidence: 0 };
  }
};

export const fetchSensorData = async () => {
  try {
    const data = await fetchLiveData();
    return data.sensor_data || {};
  } catch (error) {
    console.error('Error in fetchSensorData:', error);
    return {};
  }
};

export const fetchLatestRecord = async () => {
  try {
    const data = await fetchLiveData();
    if (data.sensor_data && data.sensor_data.prediction) {
      const pred = data.sensor_data.prediction;
      return {
        ...pred,
        status: pred.label ? pred.label.toLowerCase() : 'normal',
        timestamp: data.sensor_data.timestamp,
        image: null, 
      };
    }
    return null;
  } catch (error) {
    console.error('Error in fetchLatestRecord:', error);
    return null;
  }
};

export const deleteRecord = async (id) => {
  // FastAPI doesn't persist history across restarts in this mock, so delete is a no-op 
  // or restricted.
  console.log('Delete not implemented for FastAPI history');
  return { success: true };
};

export default apiClient;
