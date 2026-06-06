import { useQuery } from '@tanstack/react-query'
import { useParams, Link } from 'react-router-dom'
import api from '@/lib/api'

interface AssetDetail {
  id: string
  name: string
  slug: string
  description: string
  long_description: string | null
  price_type: string[]
  pricing_config: any
  status: string
  current_version: string
  preview_images: string[]
  demo_url: string | null
  file_size: number | null
  download_count: number
  view_count: number
  rating: number | null
  review_count: number
  license_type: string | null
  created_at: string
  published_at: string | null
  seller: {
    id: string
    nickname: string
    store_name: string | null
    total_sales: number
  }
  category: {
    name: string
    slug: string
  }
  tags: Array<{ tag: { name: string; slug: string } }>
}

export default function AssetDetailPage() {
  const { slug } = useParams<{ slug: string }>()

  const { data: asset, isLoading } = useQuery({
    queryKey: ['asset', slug],
    queryFn: async () => {
      const { data } = await api.get(`/assets/${slug}`)
      return data as AssetDetail
    },
  })

  if (isLoading) {
    return <div className="text-gray-500">Loading...</div>
  }

  if (!asset) {
    return <div className="text-gray-500">Asset not found</div>
  }

  return (
    <div className="max-w-4xl mx-auto">
      <Link to="/assets" className="text-sm text-gray-500 hover:text-gray-700 mb-4 inline-block">
        ← Back to assets
      </Link>

      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        {/* Preview Images */}
        {asset.preview_images?.length > 0 && (
          <div className="aspect-video bg-gray-100">
            <img
              src={asset.preview_images[0]}
              alt={asset.name}
              className="w-full h-full object-cover"
            />
          </div>
        )}

        <div className="p-8">
          {/* Header */}
          <div className="mb-6">
            <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
              <Link
                to={`/assets?category=${asset.category?.slug}`}
                className="hover:text-indigo-600"
              >
                {asset.category?.name}
              </Link>
              <span>•</span>
              <span>v{asset.current_version}</span>
            </div>
            <h1 className="text-3xl font-bold text-gray-900">{asset.name}</h1>
          </div>

          {/* Seller Info */}
          <div className="flex items-center gap-4 mb-6 pb-6 border-b border-gray-200">
            <div className="w-12 h-12 bg-gray-200 rounded-full flex items-center justify-center text-lg font-bold text-gray-600">
              {(asset.seller?.nickname || 'U')[0].toUpperCase()}
            </div>
            <div>
              <div className="font-medium text-gray-900">
                {asset.seller?.store_name || asset.seller?.nickname}
              </div>
              <div className="text-sm text-gray-500">
                {asset.seller?.total_sales || 0} sales
              </div>
            </div>
          </div>

          {/* Description */}
          <div className="mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-2">Description</h2>
            <p className="text-gray-600 whitespace-pre-wrap">{asset.description}</p>
          </div>

          {/* Long Description */}
          {asset.long_description && (
            <div className="mb-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-2">
                Detailed Description
              </h2>
              <p className="text-gray-600 whitespace-pre-wrap">
                {asset.long_description}
              </p>
            </div>
          )}

          {/* Tags */}
          {asset.tags?.length > 0 && (
            <div className="mb-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-2">Tags</h2>
              <div className="flex flex-wrap gap-2">
                {asset.tags.map(({ tag }) => (
                  <Link
                    key={tag.slug}
                    to={`/assets?tag=${tag.slug}`}
                    className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm hover:bg-gray-200"
                  >
                    {tag.name}
                  </Link>
                ))}
              </div>
            </div>
          )}

          {/* Stats */}
          <div className="flex gap-6 text-sm text-gray-500 mb-6">
            <span>{asset.download_count} downloads</span>
            <span>{asset.view_count} views</span>
            {asset.rating && <span>⭐ {asset.rating.toFixed(1)}</span>}
          </div>

          {/* Purchase Button */}
          <div className="border-t border-gray-200 pt-6">
            {asset.price_type?.includes('FREE') ? (
              <button className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700">
                Get for Free
              </button>
            ) : (
              <button className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700">
                Buy Now
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}