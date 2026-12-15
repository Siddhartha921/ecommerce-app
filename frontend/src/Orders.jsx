// frontend/src/Orders.jsx

import { useEffect, useState } from "react";

import api from "./api";

function Orders({ onBack, onLogout }) {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;

    api
      .get("/orders/")
      .then((response) => {
        if (!ignore) {
          // The orders endpoint isn't paginated, so the response is the list itself
          setOrders(response.data);
        }
      })
      .catch((err) => {
        if (ignore) {
          return;
        }
        if (err.response?.status === 401) {
          onLogout();
          return;
        }
        setError("Could not load your orders.");
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false);
        }
      });

    return () => {
      ignore = true;
    };
    // onLogout is recreated on every App render, so it's left out to avoid refetching
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <main className="container">
      <header>
        <h1>Your orders</h1>
        <button onClick={onBack}>Back to products</button>
      </header>

      {loading && <p>Loading orders...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && !error && orders.length === 0 && <p>You have no orders yet.</p>}

      <ul className="product-list">
        {orders.map((order) => (
          <li key={order.id} className="product-card">
            <h2>Order #{order.id}</h2>
            <p>Placed: {new Date(order.created_at).toLocaleString()}</p>
            <p>Status: {order.status}</p>
            <p>Total: {order.total}</p>

            <ul>
              {order.items.map((item) => (
                <li key={item.id}>
                  {item.product_name} × {item.quantity} at {item.unit_price} = {item.line_total}
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
    </main>
  );
}

export default Orders;