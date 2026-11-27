
import { useState } from 'react'

function Cart() {
  const [items, setItems] = useState([
    { id: 1, name: 'MacBook Pro', price: 15000, quantity: 1 },
    { id: 2, name: 'iPhone 17', price: 12000, quantity: 1 },
  ])

  function changeQuantity(id, amount) {
    setItems(items
      .map(item =>
        item.id === id
          ? { ...item, quantity: item.quantity + amount }
          : item
      )
      .filter(item => item.quantity > 0)
    )
  }

  function removeItem(id) {
    setItems(items.filter(item => item.id !== id))
  }

  const total = items.reduce(
    (sum, item) => sum + item.price * item.quantity, 0
  )

  return (
    <div className="min-h-screen bg-slate-50 p-8">
      <div className="mx-auto max-w-4xl">
        <h1 className="mb-8 text-3xl font-bold">Shopping Cart 🛒</h1>

        {items.length === 0 ? (
          <p className="rounded-xl bg-white p-8 text-center">
            Your cart is empty!
          </p>
        ) : (
          <>
            {items.map(item => (
              <div key={item.id} className="mb-4 flex items-center justify-between rounded-xl bg-white p-5 shadow-sm">
                <div>
                  <h2 className="font-bold">{item.name}</h2>
                  <p className="text-indigo-600">
                    {item.price.toLocaleString()} сомонӣ
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <button
                    onClick={() => changeQuantity(item.id, -1)}
                    className="rounded bg-slate-200 px-3 py-1"
                  >
                    -
                  </button>

                  <span>{item.quantity}</span>

                  <button
                    onClick={() => changeQuantity(item.id, 1)}
                    className="rounded bg-slate-200 px-3 py-1"
                  >
                    +
                  </button>

                  <button
                    onClick={() => removeItem(item.id)}
                    className="ml-3 text-red-600"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}

            <div className="mt-8 rounded-xl bg-white p-6 shadow-sm">
              <h2 className="text-xl font-bold">
                Total: {total.toLocaleString()} сомонӣ
              </h2>

              <button className="mt-5 w-full rounded-lg bg-indigo-600 p-3 text-white">
                Checkout
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

export default Cart
