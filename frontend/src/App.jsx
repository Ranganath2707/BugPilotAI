
import { lazy, Suspense } from 'react'

import {
  BrowserRouter,
  Routes,
  Route,
} from 'react-router-dom'

import { LoaderCircle } from 'lucide-react'
import { Toaster } from 'sonner'

import MainLayout from './components/layout/MainLayout'
import { navigation } from './constants/navigation'

const Dashboard = lazy(
  () => import('./pages/Dashboard')
)

const PlaceholderPage = lazy(
  () => import('./pages/PlaceholderPage')
)

function PageLoader() {
  return (
    <div
      role="status"
      className="flex min-h-[60vh] flex-col items-center justify-center"
    >
      <LoaderCircle
        size={40}
        className="animate-spin text-brand-light"
      />

      <p className="mt-4 text-sm text-text-secondary">
        Loading workspace...
      </p>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>

      <Toaster
        theme="dark"
        position="top-right"
        richColors
      />

      <Routes>

        <Route element={<MainLayout />}>

          <Route
            index
            element={
              <Suspense fallback={<PageLoader />}>
                <Dashboard />
              </Suspense>
            }
          />

          {navigation
            .filter((item) => item.path !== '/')
            .map((item) => (
              <Route
                key={item.path}
                path={item.path}
                element={
                  <Suspense fallback={<PageLoader />}>
                    <PlaceholderPage title={item.name} />
                  </Suspense>
                }
              />
            ))}

          <Route
            path="*"
            element={
              <Suspense fallback={<PageLoader />}>
                <PlaceholderPage title="Page Not Found" />
              </Suspense>
            }
          />

        </Route>

      </Routes>

    </BrowserRouter>
  )
}

export default App
