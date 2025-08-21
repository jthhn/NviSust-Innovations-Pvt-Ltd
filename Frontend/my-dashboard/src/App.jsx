// App.jsx

// import routing helpers
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"

// import your pages
import ProductsPage from "./pages/ProductsPage"
import OrdersPage from "./pages/OrdersPage"
import NewOrderPage from "./pages/NewOrderPage"

export default function App() {
  return (
    // BrowserRouter enables routing
    <BrowserRouter>
      {/* Routes container holds all paths */}
      <Routes>
        {/* products list page */}
        <Route path="/products" element={<ProductsPage />} />
        
        {/* orders history */}
        <Route path="/orders" element={<OrdersPage />} />
        
        {/* place new order */}
        <Route path="/orders/new" element={<NewOrderPage />} />
        
        {/* optional redirect from root → /products */}
        <Route path="/" element={<Navigate to="/products" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
