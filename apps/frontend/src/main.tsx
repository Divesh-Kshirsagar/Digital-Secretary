import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { ErrorBoundary } from "react-error-boundary";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { Toaster } from "sonner";
import { ErrorFallback } from "./components/common/ErrorFallback";
import { ThemeProvider } from "./components/ThemeProvider";
import "./index.css";

import App from "./App.tsx";
import { ProtectedRoute } from "./features/auth/components/ProtectedRoute.tsx";
import { AuthProvider } from "./features/auth/hooks/useAuth.tsx";
import ForgotPassword from "./features/auth/pages/ForgotPassword.tsx";
import Login from "./features/auth/pages/Login.tsx";
import Register from "./features/auth/pages/Register.tsx";
import ResetPassword from "./features/auth/pages/ResetPassword.tsx";
import VerifyEmail from "./features/auth/pages/VerifyEmail.tsx";
import { BillingProvider } from "./features/billing/hooks/useBilling.tsx";
import BillingSettings from "./features/billing/pages/BillingSettings.tsx";
import Dashboard from "./features/dashboard/pages/Dashboard.tsx";
import { MemberManagement } from "./features/organizations/pages/MemberManagement.tsx";
import { OrganizationCreation } from "./features/organizations/pages/OrganizationCreation.tsx";
import { OrganizationSettings } from "./features/organizations/pages/OrganizationSettings.tsx";
import Profile from "./features/profile/pages/Profile.tsx";
import { ProjectSettings } from "./features/projects/pages/ProjectSettings.tsx";
import { ProjectsDashboard } from "./features/projects/pages/ProjectsDashboard.tsx";
import { ProjectWorkspace } from "./features/projects/pages/ProjectWorkspace.tsx";

const queryClient = new QueryClient();

createRoot(document.getElementById("root")!).render(
	<StrictMode>
		<QueryClientProvider client={queryClient}>
			<ThemeProvider defaultTheme="system" storageKey="vite-ui-theme">
				<BrowserRouter>
					<ErrorBoundary FallbackComponent={ErrorFallback}>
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
									<Route
										element={
											<BillingProvider>
												<App />
											</BillingProvider>
										}
									>
										<Route path="/dashboard" element={<Dashboard />} />
										<Route path="/profile" element={<Profile />} />
										<Route
											path="/settings/billing"
											element={<BillingSettings />}
										/>
										<Route
											path="/organizations/new"
											element={<OrganizationCreation />}
										/>
										<Route
											path="/organizations/:orgId/settings"
											element={<OrganizationSettings />}
										/>
										<Route
											path="/organizations/:orgId/members"
											element={<MemberManagement />}
										/>
										<Route path="/projects" element={<ProjectsDashboard />} />
										<Route
											path="/projects/:projectId"
											element={<ProjectWorkspace />}
										/>
										<Route
											path="/projects/:projectId/settings"
											element={<ProjectSettings />}
										/>
									</Route>
								</Route>

								{/* Default */}
								<Route
									path="/"
									element={<Navigate to="/dashboard" replace />}
								/>
								<Route
									path="*"
									element={<Navigate to="/dashboard" replace />}
								/>
							</Routes>
						</AuthProvider>
					</ErrorBoundary>
				</BrowserRouter>
				<Toaster position="top-right" />
			</ThemeProvider>
		</QueryClientProvider>
	</StrictMode>,
);
