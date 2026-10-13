import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { Product } from "../types";

export function HomePage() {
  const [products, setProducts] = useState<Product[]>([]);

  useEffect(() => {
    api.products().then(setProducts).catch(console.error);
  }, []);

  return (
    <div>
      <section className="hero">
        <div className="accent-bar" />
        <h1>Информационные сервисы НРД</h1>
        <p>Посмотрите, какие данные доступны и как они помогают решать рабочие задачи</p>
      </section>

      <section className="product-grid">
        {products.map((p) => (
          <article className="product-card" key={p.id}>
            <h2>{p.title}</h2>
            <p>{p.short}</p>
            <ul>
              {p.examples.slice(0, 4).map((e) => (
                <li key={e}>{e}</li>
              ))}
            </ul>
            <Link
              className="btn btn-primary"
              to={p.route}
              onClick={() => api.track("product_view", { product: p.id })}
            >
              Посмотреть возможности
            </Link>
          </article>
        ))}
      </section>
    </div>
  );
}
