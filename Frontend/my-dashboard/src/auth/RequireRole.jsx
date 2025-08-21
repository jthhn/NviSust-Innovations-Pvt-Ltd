// src/auth/RequireRole.jsx
import { useAuth } from './AuthContext'
import { Navigate } from 'react-router-dom'

export default function RequireRole({ role, children }) {
  const { state } = useAuth()
  if (state.role !== role) return <Navigate to="/products" replace />
  return children
}
