import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'

interface Category {
  id: string
  name: string
  slug: string
  description: string | null
  icon: string | null
}

export default function HomePage() {
  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => {
      const res = await fetch('/api/categories?include_children=true')
      return res.json() as Promise<Category[]>
    },
  })

  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <section className="text-center py-20">
        <h1 className="text-5xl font-bold text-gray-900 mb-6">
          开发者数字资产市场
        </h1>
        <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          发现和交易 AI 智能体、Prompt 模板、代码片段等高质量数字资产。
          所有资产经过沙箱测试验证，安全可靠。
        </p>
        <div className="flex gap-4 justify-center">
          <Link
            to="/assets"
            className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            浏览资产
          </Link>
          <Link
            to="/register"
            className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
          >
            开始销售
          </Link>
        </div>
      </section>

      {/* Categories */}
      <section>
        <h2 className="text-2xl font-bold text-gray-900 mb-6">浏览分类</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
          {categories?.map((cat) => (
            <Link
              key={cat.id}
              to={`/assets?category=${cat.slug}`}
              className="p-6 bg-white rounded-lg border border-gray-200 hover:border-indigo-300 hover:shadow-md transition-all"
            >
              <div className="text-3xl mb-2">{cat.icon || '📦'}</div>
              <h3 className="font-semibold text-gray-900">{cat.name}</h3>
              {cat.description && (
                <p className="text-sm text-gray-500 mt-1">{cat.description}</p>
              )}
            </Link>
          ))}
        </div>
      </section>

      {/* Featured Assets */}
      <section>
        <h2 className="text-2xl font-bold text-gray-900 mb-6">精选资产</h2>
        <div className="text-gray-500">
          暂无精选资产。成为第一个发布者！
        </div>
      </section>
    </div>
  )
}
