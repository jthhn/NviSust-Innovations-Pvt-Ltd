// point to Django API backend
const BASE = 'http://127.0.0.1:8000'


export const getProducts = () => fetch(`${BASE}/products`).then(r => r.json())
export const createProduct = (data, token) =>
  fetch(`${BASE}/products`, { method:'POST', headers:{'Content-Type':'application/json', ...(token?{Authorization:`Bearer ${token}`}:{})}, body:JSON.stringify(data)}).then(r=>r.json())

export const getOrders = () => fetch(`${BASE}/orders`).then(r => r.json())
export const createOrder = (data) =>
  fetch(`${BASE}/orders`, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)}).then(r=>r.json())
