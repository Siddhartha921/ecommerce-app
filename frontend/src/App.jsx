// frontend/src/App.jsx

import { useEffect, useState } from "react";

import api from "./api";
import Login from "./Login";
import "./App.css";

function App() {
  const [loggedIn, setLoggedIn] = useState(Boolean(localStorage.getItem("access_token")));
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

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

  function handleLogout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setLoggedIn(false);
    setProducts([]);
  }

  if (!loggedIn) {
    return <Login onLogin={() => setLoggedIn(true)} />;
  }

  return (
    <main className="container">
      <header>
        <h1>Products</h1>
        <button onClick={handleLogout}>Log out</button>
      </header>

      <input
        type="search"
        placeholder="Search products"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
      />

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
          </li>
        ))}
      </ul>
    </main>
  );
}

export default App;