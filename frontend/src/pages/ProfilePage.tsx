import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import api from '@/lib/api'
import { useAuthStore } from '@/lib/store'

export default function ProfilePage() {
  const navigate = useNavigate()
  const { user, isAuthenticated, logout } = useAuthStore()

  const { data: currentUser } = useQuery({
    queryKey: ['currentUser'],
    queryFn: async () => {
      const { data } = await api.get('/auth/me')
      return data
    },
    enabled: isAuthenticated,
  })

  if (!isAuthenticated) {
    navigate('/login')
    return null
  }

  const handleLogout = () => {
    logout()
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    navigate('/')
  }

  const userData = currentUser || user

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Profile</h1>

      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <div className="flex items-start gap-4 mb-6">
          <div className="w-20 h-20 bg-gray-200 rounded-full flex items-center justify-center text-2xl font-bold text-gray-600">
            {(userData?.nickname || 'U')[0].toUpperCase()}
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-900">{userData?.nickname}</h2>
            <p className="text-gray-500">{userData?.email}</p>
            <span className="inline-block mt-2 px-2 py-1 bg-indigo-100 text-indigo-700 text-sm rounded">
              {userData?.role || 'USER'}
            </span>
          </div>
        </div>

        {userData?.bio && (
          <div className="mb-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Bio</h3>
            <p className="text-gray-700">{userData.bio}</p>
          </div>
        )}

        {userData?.store_name && (
          <div className="mb-6">
            <h3 className="text-sm font-medium text-gray-500 mb-1">Store Name</h3>
            <p className="text-gray-700">{userData.store_name}</p>
          </div>
        )}

        <div className="border-t border-gray-200 pt-6">
          <button
            onClick={handleLogout}
            className="px-4 py-2 text-red-600 border border-red-600 rounded-lg hover:bg-red-50"
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  )
}