// frontend/src/App.jsx

import { useEffect, useState } from "react";

import api, { getErrorMessage } from "./api";
import Cart from "./Cart";
import Login from "./Login";
import Orders from "./Orders";
import "./App.css";

function App() {
  const [loggedIn, setLoggedIn] = useState(Boolean(localStorage.getItem("access_token")));
  const [view, setView] = useState("products");
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!loggedIn) {
      return;
    }

    let ignore = false;

    setLoading(true);
    setError("");

    api
      .get("/products/", {
        params: { search: search || undefined },
      })
      .then((response) => {
        if (!ignore) {
          setProducts(response.data.results);
        }
      })
      .catch(() => {
        if (!ignore) {
          setError("Could not load products. Is the Django server running?");
        }
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false);
        }
      });

    return () => {
      ignore = true;
    };
  }, [search, loggedIn]);

  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setLoggedIn(false);
    setView("products");
    setProducts([]);
    setMessage("");
    setError("");
  }

  async function addToCart(product) {
    setMessage("");
    setError("");
    try {
      await api.post("/cart/items/", { product_id: product.id, quantity: 1 });
      setMessage(`${product.name} added to cart.`);
    } catch (err) {
      if (err.response?.status === 401) {
        logout();
        return;
      }
      setError(getErrorMessage(err, "Could not add to cart."));
    }
  }

  if (!loggedIn) {
    return <Login onLogin={() => setLoggedIn(true)} />;
  }

  if (view === "cart") {
    return <Cart onBack={() => setView("products")} onLogout={logout} />;
  }

  if (view === "orders") {
    return <Orders onBack={() => setView("products")} onLogout={logout} />;
  }

  return (
    <main className="container">
      <header>
        <h1>Products</h1>
        <div>
          <button onClick={() => setView("cart")}>Cart</button>
          <button onClick={() => setView("orders")}>Orders</button>
          <button onClick={logout}>Log out</button>
        </div>
      </header>

      <input
        type="search"
        placeholder="Search products"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
      />

      {message && <p className="success">{message}</p>}
      {loading && <p>Loading...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && !error && products.length === 0 && <p>No products found.</p>}

      <ul className="product-list">
        {products.map((product) => (
          <li key={product.id} className="product-card">
            <h2>{product.name}</h2>
            <p>Category: {product.category.name}</p>
            <p>Price: {product.price}</p>
            <p>{product.stock > 0 ? `${product.stock} in stock` : "Out of stock"}</p>
            <button disabled={product.stock === 0} onClick={() => addToCart(product)}>
              Add to cart
            </button>
          </li>
        ))}
      </ul>
    </main>
  );
}

export default App;