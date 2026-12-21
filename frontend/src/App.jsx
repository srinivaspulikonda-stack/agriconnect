import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import {
  LayoutDashboard,
  User,
  ShieldCheck,
  Package,
  PlusCircle,
  ClipboardList,
  MessageSquare,
  Users,
  Bell,
  Settings,
  ShoppingCart,
  Store,
  Star,
  Flag,
  ShoppingBag,
} from 'lucide-react'

import { LanguageProvider, useLanguage } from './context/LanguageContext'
import { ToastProvider } from './context/ToastContext'
import { AuthProvider } from './context/AuthContext'
import { CartProvider } from './context/CartContext'
import ProtectedRoute from './components/ProtectedRoute'
import PublicLayout from './layouts/PublicLayout'
import DashboardLayout from './layouts/DashboardLayout'

// Public Pages
import HomePage from './pages/public/HomePage'
import MarketplacePage from './pages/public/MarketplacePage'
import ProductDetailPage from './pages/public/ProductDetailPage'
import AboutPage from './pages/public/AboutPage'
import ContactPage from './pages/public/ContactPage'
import { PrivacyPolicyPage, TermsPage } from './pages/public/PolicyPages'
import CommunityPage from './pages/public/CommunityPage'
import LoginPage from './pages/public/LoginPage'
import RegisterPage from './pages/public/RegisterPage'
import ForgotPasswordPage from './pages/public/ForgotPasswordPage'

// Farmer Pages
import FarmerOverviewPage from './pages/farmer/FarmerOverviewPage'
import FarmerProfilePage from './pages/farmer/FarmerProfilePage'
import FarmerVerificationPage from './pages/farmer/FarmerVerificationPage'
import FarmerProductsPage from './pages/farmer/FarmerProductsPage'
import FarmerAddProductPage from './pages/farmer/FarmerAddProductPage'
import FarmerOrdersPage from './pages/farmer/FarmerOrdersPage'

// Customer Pages
import CustomerOverviewPage from './pages/customer/CustomerOverviewPage'
import CustomerCartPage from './pages/customer/CustomerCartPage'
import CustomerOrdersPage from './pages/customer/CustomerOrdersPage'
import CustomerReviewsPage from './pages/customer/CustomerReviewsPage'
import CustomerProfilePage from './pages/customer/CustomerProfilePage'

// Admin Pages
import AdminDashboardPage from './pages/admin/AdminDashboardPage'
import AdminFarmersPage from './pages/admin/AdminFarmersPage'
import AdminVerificationsPage from './pages/admin/AdminVerificationsPage'
import AdminCustomersPage from './pages/admin/AdminCustomersPage'
import AdminProductsPage from './pages/admin/AdminProductsPage'
import AdminOrdersPage from './pages/admin/AdminOrdersPage'
import AdminCommunityPage from './pages/admin/AdminCommunityPage'
import AdminReviewsPage from './pages/admin/AdminReviewsPage'
import AdminComplaintsPage from './pages/admin/AdminComplaintsPage'

// Shared Dashboard Pages
import MessagesPage from './pages/shared/MessagesPage'
import NotificationsPage from './pages/shared/NotificationsPage'
import SettingsPage from './pages/shared/SettingsPage'

function AppRoutes() {
  const { t } = useLanguage()

  const farmerNav = [
    { to: '/farmer', end: true, label: t.farmerNav.overview, icon: LayoutDashboard },
    { to: '/farmer/profile', label: t.farmerNav.profile, icon: User },
    { to: '/farmer/verification', label: t.farmerNav.verification, icon: ShieldCheck },
    { to: '/farmer/products', label: t.farmerNav.myProducts, icon: Package },
    { to: '/farmer/add-product', label: t.farmerNav.addProduct, icon: PlusCircle },
    { to: '/farmer/orders', label: t.farmerNav.manageOrders, icon: ClipboardList },
    { to: '/farmer/messages', label: t.farmerNav.messages, icon: MessageSquare, badgeType: 'messages' },
    { to: '/farmer/community', label: t.farmerNav.community, icon: Users },
    { to: '/farmer/notifications', label: t.farmerNav.notifications, icon: Bell, badgeType: 'notifications' },
    { to: '/farmer/settings', label: t.farmerNav.settings, icon: Settings },
  ]

  const customerNav = [
    { to: '/customer', end: true, label: t.customerNav.overview, icon: LayoutDashboard },
    { to: '/marketplace', label: t.customerNav.marketplace, icon: Store },
    { to: '/customer/cart', label: t.customerNav.cart, icon: ShoppingCart },
    { to: '/customer/orders', label: t.customerNav.orders, icon: ClipboardList },
    { to: '/customer/messages', label: t.customerNav.messages, icon: MessageSquare, badgeType: 'messages' },
    { to: '/customer/reviews', label: t.customerNav.reviews, icon: Star },
    { to: '/customer/profile', label: t.customerNav.profile, icon: User },
    { to: '/customer/notifications', label: t.customerNav.notifications, icon: Bell, badgeType: 'notifications' },
    { to: '/customer/settings', label: t.customerNav.settings, icon: Settings },
  ]

  const adminNav = [
    { to: '/admin', end: true, label: t.adminNav.dashboard, icon: LayoutDashboard },
    { to: '/admin/farmers', label: t.adminNav.farmers, icon: Users },
    { to: '/admin/verifications', label: t.adminNav.verifications, icon: ShieldCheck },
    { to: '/admin/customers', label: t.adminNav.customers, icon: ShoppingBag },
    { to: '/admin/products', label: t.adminNav.products, icon: Package },
    { to: '/admin/orders', label: t.adminNav.orders, icon: ClipboardList },
    { to: '/admin/community', label: t.adminNav.community, icon: MessageSquare },
    { to: '/admin/reviews', label: t.adminNav.reviews, icon: Star },
    { to: '/admin/complaints', label: t.adminNav.complaints, icon: Flag },
    { to: '/admin/notifications', label: t.adminNav.notifications, icon: Bell, badgeType: 'notifications' },
    { to: '/admin/settings', label: t.adminNav.settings, icon: Settings },
  ]

  return (
    <Routes>
      {/* Public Marketplace & Community Routes */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/marketplace" element={<MarketplacePage />} />
        <Route path="/marketplace/:id" element={<ProductDetailPage />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/community" element={<CommunityPage />} />
        <Route path="/contact" element={<ContactPage />} />
        <Route path="/privacy-policy" element={<PrivacyPolicyPage />} />
        <Route path="/terms" element={<TermsPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      </Route>

      {/* Farmer Dashboard Routes */}
      <Route
        path="/farmer"
        element={
          <ProtectedRoute roles={['farmer']}>
            <DashboardLayout title="Farmer Portal" navItems={farmerNav} notificationRoute="/farmer/notifications" />
          </ProtectedRoute>
        }
      >
        <Route index element={<FarmerOverviewPage />} />
        <Route path="profile" element={<FarmerProfilePage />} />
        <Route path="verification" element={<FarmerVerificationPage />} />
        <Route path="products" element={<FarmerProductsPage />} />
        <Route path="add-product" element={<FarmerAddProductPage />} />
        <Route path="orders" element={<FarmerOrdersPage />} />
        <Route path="messages" element={<MessagesPage />} />
        <Route path="community" element={<CommunityPage embedded />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      {/* Customer Dashboard Routes */}
      <Route
        path="/customer"
        element={
          <ProtectedRoute roles={['customer']}>
            <DashboardLayout title="Customer Portal" navItems={customerNav} notificationRoute="/customer/notifications" />
          </ProtectedRoute>
        }
      >
        <Route index element={<CustomerOverviewPage />} />
        <Route path="cart" element={<CustomerCartPage />} />
        <Route path="orders" element={<CustomerOrdersPage />} />
        <Route path="messages" element={<MessagesPage />} />
        <Route path="reviews" element={<CustomerReviewsPage />} />
        <Route path="profile" element={<CustomerProfilePage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      {/* Admin Dashboard Routes */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute roles={['admin']}>
            <DashboardLayout title="Admin Portal" navItems={adminNav} notificationRoute="/admin/notifications" />
          </ProtectedRoute>
        }
      >
        <Route index element={<AdminDashboardPage />} />
        <Route path="farmers" element={<AdminFarmersPage />} />
        <Route path="verifications" element={<AdminVerificationsPage />} />
        <Route path="customers" element={<AdminCustomersPage />} />
        <Route path="products" element={<AdminProductsPage />} />
        <Route path="orders" element={<AdminOrdersPage />} />
        <Route path="community" element={<AdminCommunityPage />} />
        <Route path="reviews" element={<AdminReviewsPage />} />
        <Route path="complaints" element={<AdminComplaintsPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <LanguageProvider>
        <ToastProvider>
          <AuthProvider>
            <CartProvider>
              <AppRoutes />
            </CartProvider>
          </AuthProvider>
        </ToastProvider>
      </LanguageProvider>
    </BrowserRouter>
  )
}
