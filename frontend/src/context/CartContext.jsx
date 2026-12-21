import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import api from '../services/api'
import { useAuth } from './AuthContext'

const CartContext = createContext(null)

export function CartProvider({ children }) {
  const { user } = useAuth()
  const [cart, setCart] = useState({ items: [], total_items: 0, subtotal_amount: 0, final_amount: 0 })
  const [loading, setLoading] = useState(false)

  const refreshCart = useCallback(async () => {
    if (!user || user.role !== 'customer') {
      setCart({ items: [], total_items: 0, subtotal_amount: 0, final_amount: 0 })
      return
    }
    setLoading(true)
    try {
      const { data } = await api.get('/cart')
      setCart(data)
    } catch {
      // Ignore if logged out
    } finally {
      setLoading(false)
    }
  }, [user])

  useEffect(() => {
    refreshCart()
  }, [refreshCart])

  const addToCart = async (productId, quantity = 1) => {
    const { data } = await api.post('/cart/items', { product_id: productId, quantity })
    setCart(data)
    return data
  }

  const updateItemQuantity = async (itemId, quantity) => {
    const { data } = await api.put(`/cart/items/${itemId}`, { quantity })
    setCart(data)
    return data
  }

  const removeItem = async (itemId) => {
    const { data } = await api.delete(`/cart/items/${itemId}`)
    setCart(data)
    return data
  }

  const clearCart = async () => {
    await api.delete('/cart')
    setCart({ items: [], total_items: 0, subtotal_amount: 0, final_amount: 0 })
  }

  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        refreshCart,
        addToCart,
        updateItemQuantity,
        removeItem,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  )
}

export function useCart() {
  const ctx = useContext(CartContext)
  if (!ctx) throw new Error('useCart must be used within CartProvider')
  return ctx
}
