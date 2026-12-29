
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

const Projects = lazy(
  () => import('./pages/Projects')
)

const WebsiteScanner = lazy(
  () => import('./pages/WebsiteScanner')
)

const AIGeneration = lazy(
  () => import('./pages/AIGeneration')
)

const TestCases = lazy(() => import('./pages/TestCases'))

const ReviewApproval = lazy(() => import('./pages/ReviewApproval'))

const TestExecution = lazy(() => import('./pages/TestExecution'))

const DefectManagement = lazy(() => import('./pages/DefectManagement'))

const Traceability = lazy(() => import('./pages/Traceability'))

const Reports = lazy(() => import('./pages/Reports'))

const PlaceholderPage = lazy(
  () => import('./pages/PlaceholderPage')
)


function PageLoader() {

  return (

    <div className="flex min-h-[60vh] flex-col items-center justify-center">

      <LoaderCircle
        size={36}
        className="animate-spin text-brand-light"
      />

      <p className="mt-4 text-sm text-text-secondary">

        Loading module...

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
        closeButton
      />

      <Suspense fallback={<PageLoader />}>

        <Routes>

          <Route element={<MainLayout />}>

            <Route
              index
              element={<Dashboard />}
            />

            <Route
              path="/projects"
              element={<Projects />}
            />

            <Route
              path="/scanner"
              element={<WebsiteScanner />}
            />

            <Route
              path="/ai-generation"
              element={<AIGeneration />}
            />

            <Route path="/test-cases" element={<TestCases />} />

            <Route path="/review" element={<ReviewApproval />} />

            <Route path="/execution" element={<TestExecution />} />

<Route path="/defects" element={<DefectManagement />} />

<Route path="/traceability" element={<Traceability />} />

<Route path="/reports" element={<Reports />} />

{navigation
              .filter(
                (item) =>
                  ![
                    '/',
                    '/projects',
                    '/scanner',
                    '/ai-generation',
                    '/test-cases',
                    '/review',
              '/execution',
              '/defects',
              '/reports',
              '/traceability',
                  ].includes(item.path)
              )
              .map((item) => (

                <Route
                  key={item.path}
                  path={item.path}
                  element={
                    <PlaceholderPage
                      title={item.name}
                    />
                  }
                />

              ))}

            <Route
              path="*"
              element={
                <PlaceholderPage
                  title="Page Not Found"
                />
              }
            />

          </Route>

        </Routes>

      </Suspense>

    </BrowserRouter>

  )

}

export default App





