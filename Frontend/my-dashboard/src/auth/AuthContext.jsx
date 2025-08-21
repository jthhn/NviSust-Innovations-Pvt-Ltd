// src/auth/AuthContext.jsx

// import React createContext for sharing auth state
import { createContext, useReducer, useContext } from 'react'

// create context object
const AuthContext = createContext()

// initial auth state with anonymous role
const initial = { user: null, role: 'guest' }

// reducer handles login/logout actions
const reducer = (state, action) => {
  // when logging in, set user and role
  if (action.type === 'LOGIN') {
    return { user: action.user, role: action.role }
  }
  // when logging out, reset to guest
  if (action.type === 'LOGOUT') {
    return { user: null, role: 'guest' }
  }
  // default returns unchanged state
  return state
}

// provider wraps app and exposes state/dispatch
export const AuthProvider = ({ children }) => {
  // create reducer state pair
  const [state, dispatch] = useReducer(reducer, initial)
  // provide value to descendants
  return <AuthContext.Provider value={{ state, dispatch }}>{children}</AuthContext.Provider>
}

// custom hook for easy usage
export const useAuth = () => useContext(AuthContext)
