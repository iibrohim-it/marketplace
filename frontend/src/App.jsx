
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import Login from './pages/Login'
import Register from './pages/Register'
import Cart from './pages/Cart'
import Products from './pages/Products'


function Home() {
  return (
    <div className="min-h-screen bg-slate-50">
      <nav className="flex items-center justify-between bg-white px-10 py-5 shadow">
        <Link to="/" className="text-2xl font-bold text-indigo-600">
          MarketPlace
        </Link>

        <div className="flex gap-4">
          <Link to="/login" className="rounded-lg border px-5 py-2">
            Login
          </Link>
          <Link to="/register" className="rounded-lg bg-indigo-600 px-5 py-2 text-white">
            Register
          </Link>
        </div>
      </nav>

      <main className="mx-auto max-w-6xl px-6 py-20 text-center">
        <h1 className="text-5xl font-bold text-slate-800">
          Welcome to MarketPlace
        </h1>
        <p className="mt-5 text-lg text-slate-500">
          Buy and sell products easily.
        </p>
      </main>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/cart" element={<Cart />} />
        <Route path="/products" element={<Products />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
