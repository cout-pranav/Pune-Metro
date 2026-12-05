import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { createBrowserRouter, RouterProvider } from 'react-router'
import '@/i18n'
import '@/index.css'
import { Toaster } from '@/components/ui/sonner'
import HomePage from '@/routes/HomePage'
import CommunityPage from '@/routes/CommunityPage'
import NotFound from '@/routes/NotFound'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60_000,
      retry: 1,
    },
  },
})

const router = createBrowserRouter([
  { path: '/', element: <HomePage /> },
  { path: '/community/:id', element: <CommunityPage /> },
  { path: '*', element: <NotFound /> },
])

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
      <Toaster position="top-center" richColors />
    </QueryClientProvider>
  </StrictMode>
)
