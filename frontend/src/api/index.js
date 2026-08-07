import axios from 'axios'

const http = axios.create({ baseURL: '', timeout: 60000 })

export const getHouses = (params = {}) => http.get('/api/houses', { params }).then(r => r.data)

export const getHouse = id => http.get(`/api/houses/${id}`).then(r => r.data)

export const sendChat = question =>
  http.post('/api/chat', { question }).then(r => r.data)
