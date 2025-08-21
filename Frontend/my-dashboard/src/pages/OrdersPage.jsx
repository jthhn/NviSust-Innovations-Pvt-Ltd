// src/pages/OrdersPage.jsx
import { useEffect, useState } from 'react'
import { getOrders } from '../api/client'

export default function OrdersPage() {
  const [orders, setOrders] = useState([])
  useEffect(()=>{ getOrders().then(setOrders) },[])
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold mb-4">Orders</h1>
      <table className="w-full border">
        <thead><tr><th className="p-2 border">#</th><th className="p-2 border">Customer</th><th className="p-2 border">Total</th><th className="p-2 border">Items</th><th className="p-2 border">Date</th></tr></thead>
        <tbody>
          {orders.map(o=>(
            <tr key={o.id}>
              <td className="p-2 border">{o.id}</td>
              <td className="p-2 border">{o.customer_name}</td>
              <td className="p-2 border">{o.total_amount}</td>
              <td className="p-2 border">{o.items?.length ?? 0}</td>
              <td className="p-2 border">{new Date(o.created_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
