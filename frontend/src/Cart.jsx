// frontend/src/Cart.jsx

import { useEffect, useState } from "react";

import api, { getErrorMessage } from "./api";

function Cart({ onBack, onLogout }) {
  const [cart, setCart] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  function handleFailure(err, fallback) {
    // An expired or missing token means the user must log in again
    if (err.response?.status === 401) {
      onLogout();
      return;
    }
    setError(getErrorMessage(err, fallback));
  }

  async function loadCart() {
    try {
      const response = await api.get("/cart/");
      setCart(response.data);
    } catch (err) {
      handleFailure(err, "Could not load your cart.");
    }
  }

  useEffect(() => {
    loadCart();
    // loadCart is recreated on every render, so it's intentionally left out here
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Runs a cart change, then reloads the cart from the server.
  // Reloading keeps the screen in sync with the database, including totals.
  async function runCartChange(action) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await action();
      await loadCart();
    } catch (err) {
      handleFailure(err, "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  function changeQuantity(item, quantity) {
    return runCartChange(() => api.patch(`/cart/items/${item.id}/`, { quantity }));
  }

  function removeItem(item) {
    return runCartChange(() => api.delete(`/cart/items/${item.id}/`));
  }

  async function checkout() {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const response = await api.post("/orders/checkout/");
      setMessage(`Order #${response.data.id} placed. Total: ${response.data.total}`);
      await loadCart();
    } catch (err) {
      handleFailure(err, "Checkout failed.");
    } finally {
      setBusy(false);
    }
  }

  if (!cart) {
    return (
      <main className="container">
        {error ? <p className="error">{error}</p> : <p>Loading cart...</p>}
      </main>
    );
  }

  return (
    <main className="container">
      <header>
        <h1>Your cart</h1>
        <button onClick={onBack}>Back to products</button>
      </header>

      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}

      {cart.items.length === 0 ? (
        <p>Your cart is empty.</p>
      ) : (
        <ul className="product-list">
          {cart.items.map((item) => (
            <li key={item.id} className="product-card">
              <h2>{item.product_name}</h2>
              <p>Unit price: {item.product_price}</p>

              <div>
                <button
                  disabled={busy || item.quantity <= 1}
                  onClick={() => changeQuantity(item, item.quantity - 1)}
                >
                  -
                </button>
                <span> {item.quantity} </span>
                <button
                  disabled={busy}
                  onClick={() => changeQuantity(item, item.quantity + 1)}
                >
                  +
                </button>
              </div>

              <p>Line total: {item.line_total}</p>
              <button disabled={busy} onClick={() => removeItem(item)}>
                Remove
              </button>
            </li>
          ))}
        </ul>
      )}

      {cart.items.length > 0 && (
        <div>
          <p>Total: {cart.total}</p>
          <button disabled={busy} onClick={checkout}>
            Place order
          </button>
        </div>
      )}
    </main>
  );
}

export default Cart;