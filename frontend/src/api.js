import axios from "axios";

const api = axios.create({
    baseURL: 'http://127.0.0.1:5000'
})

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token')

    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }
    return config
})

api.interceptors.response.use(
    (response) => response,
    (error) => {
        const status = error.response?.status
        const isLoginCall = error.config?.url === '/login'
        if ((status === 401 || status === 422) && !isLoginCall) {
            localStorage.removeItem('token')
            localStorage.removeItem('role')
            window.location.href = '/login'
        }
        return Promise.reject(error)
    }
)

export const errorMessage = (error) => {
    return error.response?.data?.message || error.message
}

export const formatDate = (iso) => {
    if (!iso) return '-'
    return new Date(iso).toLocaleString('en-IN', {
        dateStyle: 'medium',
        timeStyle: 'short'
    })
}

export default api
