import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router'
import { ThemeProvider } from './components/ThemeProvider'
import './index.css'

import App from './App.tsx'
import Dashboard from './features/dashboard/pages/Dashboard.tsx'
import Profile from './features/profile/pages/Profile.tsx'
import Login from './features/auth/pages/Login.tsx'
import Register from './features/auth/pages/Register.tsx'
import ForgotPassword from './features/auth/pages/ForgotPassword.tsx'
import ResetPassword from './features/auth/pages/ResetPassword.tsx'
import VerifyEmail from './features/auth/pages/VerifyEmail.tsx'
import { AuthProvider } from './features/auth/hooks/useAuth.tsx'
import { ProtectedRoute } from './features/auth/components/ProtectedRoute.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider defaultTheme="system" storageKey="vite-ui-theme">
      <BrowserRouter>
        <AuthProvider>
          <Routes>
          {/* Auth Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          <Route path="/verify-email" element={<VerifyEmail />} />

          {/* Protected Routes - App acts as Layout */}
          <Route element={<ProtectedRoute />}>
            <Route element={<App />}>
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/profile" element={<Profile />} />
            </Route>
          </Route>

          {/* Default */}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </ThemeProvider>
  </StrictMode>,
)
