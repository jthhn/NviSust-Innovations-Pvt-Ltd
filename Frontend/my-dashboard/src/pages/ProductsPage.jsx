// ProductsPage.jsx
import { useEffect, useState } from 'react'
import { getProducts, createProduct } from '../api/client'
import { useAuth } from '../auth/AuthContext'

export default function ProductsPage() {
  const [products, setProducts] = useState([])
  const [draft, setDraft] = useState({ sku:'', name:'', price:'0' })
  const { state } = useAuth()

  useEffect(() => { getProducts().then(setProducts) }, [])

  const onCreate = async () => {
    if (state.role !== 'admin') return alert('Admins only')
    await createProduct(draft)
    getProducts().then(setProducts)
    setDraft({ sku:'', name:'', price:'0' })
  }

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Products</h1>
      <table className="w-full border-collapse rounded-lg shadow overflow-hidden">
        <thead className="bg-gray-100">
          <tr>
            <th className="p-3 text-left">SKU</th>
            <th className="p-3 text-left">Name</th>
            <th className="p-3 text-left">Price</th>
            <th className="p-3 text-left">Stock</th>
          </tr>
        </thead>
        <tbody>
          {products.map(p => (
            <tr key={p.id} className="border-b hover:bg-gray-50">
              <td className="p-3">{p.sku}</td>
              <td className="p-3">{p.name}</td>
              <td className="p-3">₹{p.price}</td>
              <td className="p-3">{p.stock?.quantity ?? 0}</td>
            </tr>
          ))}
          {state.role === 'admin' && (
            <tr className="bg-gray-50">
              <td className="p-3">
                <input className="border rounded p-2 w-full"
                       value={draft.sku}
                       onChange={e=>setDraft({...draft, sku:e.target.value})}/>
              </td>
              <td className="p-3">
                <input className="border rounded p-2 w-full"
                       value={draft.name}
                       onChange={e=>setDraft({...draft, name:e.target.value})}/>
              </td>
              <td className="p-3">
                <input className="border rounded p-2 w-full"
                       value={draft.price}
                       onChange={e=>setDraft({...draft, price:e.target.value})}/>
              </td>
              <td className="p-3">
                <button onClick={onCreate}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                  Add
                </button>
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  )
}
