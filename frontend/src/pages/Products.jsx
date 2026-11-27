
import { useEffect, useState } from 'react'
import api from '../services/api'

function Products() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    async function getProducts() {
      try {
        const response = await api.get('products/')

        setProducts(
          Array.isArray(response.data)
            ? response.data
            : response.data.results || []
        )
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          'Маҳсулотҳоро гирифтан нашуд.'
        )
      } finally {
        setLoading(false)
      }
    }

    getProducts()
  }, [])

  
async function addToCart(productId) {
  setMessage('')

  try {
    const response = await api.post('cart-items/', {
      product_id: productId,
    })

    console.log('SUCCESS:', response.data)
    setMessage('Product added to cart successfully!')

  } catch (err) {
    console.log('STATUS:', err.response?.status)
    console.log('ERROR DATA:', err.response?.data)

    const detail = err.response?.data?.detail

    if (err.response?.status === 401) {
      setMessage('Аввал Login кун!')
    } else if (
      String(detail || '').includes('already in your cart')
    ) {
      setMessage('Ин маҳсулот аллакай дар Cart ҳаст!')
    } else {
      setMessage(
        JSON.stringify(err.response?.data) ||
        err.message
      )
    }
  }
}


  if (loading) {
    return <p className="p-10 text-center">Loading products...</p>
  }

  if (error) {
    return <p className="p-10 text-center text-red-600">{error}</p>
  }

  return (
    <div className="min-h-screen bg-slate-50 p-8">
      <h1 className="mb-8 text-3xl font-bold">
        Our Products
      </h1>

      {message && (
        <p className="mb-5 rounded-lg bg-indigo-100 p-3 text-indigo-700">
          {message}
        </p>
      )}

      {products.length === 0 ? (
        <p>Ҳоло ягон маҳсулот нест.</p>
      ) : (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {products.map(product => (
            <div
              key={product.id}
              className="overflow-hidden rounded-xl bg-white shadow"
            >
              {product.images?.length > 0 ? (
                <img
                  src={product.images[0].image}
                  alt={product.name}
                  className="h-52 w-full object-cover"
                />
              ) : (
                <div className="flex h-52 items-center justify-center bg-slate-200">
                  No image
                </div>
              )}

              <div className="p-5">
                <h2 className="text-lg font-bold">
                  {product.name}
                </h2>

                <p className="mt-2 text-sm text-slate-500">
                  {product.description}
                </p>

                <p className="mt-3 font-bold text-indigo-600">
                  {product.price} сомонӣ
                </p>

                <p className="mt-1 text-sm text-slate-500">
                  Quantity: {product.quantity}
                </p>

                <p className="mt-1 text-sm text-slate-500">
                  Category: {product.category?.name}
                </p>

                <p className="mt-1 text-sm text-slate-500">
                  Store: {product.store?.name}
                </p>

                <button
                  onClick={() => addToCart(product.id)}
                  disabled={product.quantity <= 0}
                  className="mt-4 w-full rounded-lg bg-indigo-600 p-2 text-white hover:bg-indigo-700 disabled:bg-slate-400"
                >
                  {product.quantity <= 0 ? 'Out of Stock' : 'Add to Cart'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default Products
