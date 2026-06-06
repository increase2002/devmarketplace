import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import api from '@/lib/api'

interface Asset {
  id: string
  name: string
  slug: string
  description: string
  price_type: string[]
  download_count: number
  rating: number | null
  review_count: number
  seller: { nickname: string }
  category: { name: string }
}

interface Category {
  id: string
  name: string
  slug: string
  icon: string
}

export default function AssetsPage() {
  const [searchParams] = useSearchParams()
  const categorySlug = searchParams.get('category')

  const { data: assets, isLoading: assetsLoading } = useQuery({
    queryKey: ['assets', categorySlug],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (categorySlug) params.set('category', categorySlug)
      const { data } = await api.get(`/assets?${params}`)
      return data as Asset[]
    },
  })

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => {
      const { data } = await api.get('/categories')
      return data as Category[]
    },
  })

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">
        {categorySlug
          ? categories?.find((c) => c.slug === categorySlug)?.name || 'Assets'
          : 'All Assets'}
      </h1>

      {/* Category Filter */}
      <div className="flex gap-2 mb-8 overflow-x-auto pb-2">
        <Link
          to="/assets"
          className={`px-4 py-2 rounded-full text-sm whitespace-nowrap ${
            !categorySlug
              ? 'bg-indigo-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          All
        </Link>
        {categories?.map((cat) => (
          <Link
            key={cat.id}
            to={`/assets?category=${cat.slug}`}
            className={`px-4 py-2 rounded-full text-sm whitespace-nowrap ${
              categorySlug === cat.slug
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {cat.icon} {cat.name}
          </Link>
        ))}
      </div>

      {/* Assets Grid */}
      {assetsLoading ? (
        <div className="text-gray-500">Loading assets...</div>
      ) : assets?.length === 0 ? (
        <div className="text-gray-500">No assets found.</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {assets?.map((asset) => (
            <Link
              key={asset.id}
              to={`/assets/${asset.slug}`}
              className="bg-white rounded-lg border border-gray-200 overflow-hidden hover:border-indigo-300 hover:shadow-md transition-all"
            >
              <div className="p-4">
                <div className="flex items-start justify-between mb-2">
                  <h3 className="font-semibold text-gray-900 line-clamp-1">
                    {asset.name}
                  </h3>
                </div>
                <p className="text-sm text-gray-500 line-clamp-2 mb-4">
                  {asset.description}
                </p>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">
                    by {asset.seller?.nickname || 'Unknown'}
                  </span>
                  <span className="text-indigo-600 font-medium">
                    {asset.price_type?.includes('FREE') ? 'Free' : 'From $'}
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}