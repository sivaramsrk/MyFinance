import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'multipart/form-data',
    },
});

export const uploadCSV = async (file, recordDate, shouldOverride = 0) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('record_date', recordDate);
    formData.append('shouldOverride', shouldOverride.toString());

    try {
        const response = await api.post('/upload-csv/', formData);
        return {
            success: true,
            data: response.data,
        };
    } catch (error) {
        return {
            success: false,
            error: error.response?.data || { error: error.message },
            status: error.response?.status,
        };
    }
};

export const healthCheck = async () => {
    try {
        const response = await api.get('/health/');
        return {
            success: true,
            data: response.data,
        };
    } catch (error) {
        return {
            success: false,
            error: error.message,
        };
    }
};

export const fetchTopStocks = async () => {
    try {
        const response = await axios.get(`${API_BASE_URL}/top-stocks/`);
        return {
            success: true,
            data: response.data,
        };
    } catch (error) {
        return {
            success: false,
            error: error.response?.data || { error: error.message },
        };
    }
};

export default api;
