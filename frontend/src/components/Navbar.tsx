import { Link } from 'react-router-dom'
import { useAuthStore } from '@/lib/store'

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuthStore()

  return (
    <nav className="bg-white border-b border-gray-200">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="text-xl font-bold text-indigo-600">
            DevMarketplace
          </Link>

          <div className="flex items-center gap-6">
            <Link to="/assets" className="text-gray-600 hover:text-gray-900">
              Browse Assets
            </Link>

            {isAuthenticated ? (
              <div className="flex items-center gap-4">
                <Link to="/profile" className="text-gray-600 hover:text-gray-900">
                  {user?.nickname || 'Profile'}
                </Link>
                <button
                  onClick={logout}
                  className="text-sm text-gray-500 hover:text-gray-700"
                >
                  Logout
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-4">
                <Link
                  to="/login"
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  Login
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
                >
                  Sign Up
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  )
}