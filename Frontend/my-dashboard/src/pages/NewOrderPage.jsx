// src/pages/NewOrderPage.jsx

// import hooks and api
import { useEffect, useState } from 'react'
import { getProducts, createOrder } from '../api/client'

// simple order form
export default function NewOrderPage() {
  // product catalog
  const [products, setProducts] = useState([])
  // order draft lines {product_id, quantity}
  const [lines, setLines] = useState([])
  // customer name field
  const [customer, setCustomer] = useState('Walk-in')

  // load products for selection
  useEffect(() => { getProducts().then(setProducts) }, [])

  // add a line with default qty 1
  const addLine = (pid) => {
    // avoid duplicate product lines
    if (lines.some(l => l.product_id === pid)) return
    setLines([...lines, { product_id: pid, quantity: 1 }])
  }

  // change qty with simple guard
  const setQty = (pid, q) => {
    const n = Math.max(1, parseInt(q||'1',10))
    setLines(lines.map(l => l.product_id===pid ? {...l, quantity:n} : l))
  }

  // submit order to API
  const placeOrder = async () => {
    // payload matches backend serializer
    const payload = { customer_name: customer, items: lines }
    // post and check response
    const res = await createOrder(payload)
    // basic success feedback
    alert(res?.id ? `Order #${res.id} placed` : 'Error placing order')
    // clear draft after placing
    setLines([])
  }

  // ui
  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-semibold">New Order</h1>

      <div className="flex gap-2">
        <input className="border p-2" value={customer} onChange={e=>setCustomer(e.target.value)} placeholder="Customer name" />
        <button className="border px-3" onClick={placeOrder} disabled={!lines.length}>Place Order</button>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div>
          <h2 className="font-semibold mb-2">Products</h2>
          <ul className="space-y-2">
            {products.map(p => (
              <li key={p.id} className="flex justify-between items-center border p-2">
                <div>
                  <div className="font-medium">{p.name}</div>
                  <div className="text-sm opacity-70">SKU {p.sku} • ₹{p.price} • In stock: {p.stock?.quantity ?? 0}</div>
                </div>
                <button className="border px-2"
                        onClick={()=>addLine(p.id)}
                        disabled={(p.stock?.quantity ?? 0) <= 0}>
                  Add
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h2 className="font-semibold mb-2">Cart</h2>
          <ul className="space-y-2">
            {lines.map(l => {
              const p = products.find(x => x.id === l.product_id)
              const max = p?.stock?.quantity ?? 0
              return (
                <li key={l.product_id} className="flex items-center gap-2 border p-2">
                  <div className="w-40">{p?.name}</div>
                  <input className="border p-1 w-20" type="number" min="1" max={max} value={l.quantity} onChange={e=>setQty(l.product_id, e.target.value)} />
                  <div className="text-sm opacity-70">Max: {max}</div>
                </li>
              )
            })}
          </ul>
        </div>
      </div>
    </div>
  )
}
