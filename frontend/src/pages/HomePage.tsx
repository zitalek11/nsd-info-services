import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { CKI_LANDING_URL } from "../components/AccessCta";
import { STATIC_PRODUCTS } from "../data/staticProducts";
import type { Product, ServiceCatalogItem } from "../types";

export function HomePage() {
  const [products, setProducts] = useState<Product[]>(STATIC_PRODUCTS);
  const [catalog, setCatalog] = useState<ServiceCatalogItem[]>([]);
  const [catalogOpen, setCatalogOpen] = useState(false);

  useEffect(() => {
    api
      .products()
      .then((list) => {
        if (list?.length) setProducts(list);
      })
      .catch(console.error);
    api.serviceCatalog().then(setCatalog).catch(console.error);
  }, []);

  const grouped = useMemo(() => {
    const map = new Map<string, ServiceCatalogItem[]>();
    for (const item of catalog) {
      const list = map.get(item.group) || [];
      list.push(item);
      map.set(item.group, list);
    }
    return [...map.entries()];
  }, [catalog]);

  return (
    <div>
      <section className="hero">
        <div className="accent-bar" />
        <h1>Информационные сервисы НРД</h1>
        <p>Посмотрите примеры данных НРД и разберитесь, какие задачи они закрывают</p>
      </section>

      <section className="section-block">
        <h2 className="section-title">С чего начать</h2>
        <p className="muted section-lead">
          Выберите продукт → откройте сценарий → посмотрите результат. Подключение не требуется.
        </p>
        <div className="product-grid">
          {products.map((p) => (
            <article className="product-card" key={p.id}>
              <h2>{p.title}</h2>
              <p>{p.short}</p>
              <ul>
                {(p.examples || []).slice(0, 4).map((e) => (
                  <li key={e}>{e}</li>
                ))}
              </ul>
              <Link
                className="btn btn-primary"
                to={p.route}
                onClick={() => api.track("product_view", { product: p.id })}
              >
                Посмотреть пример
              </Link>
            </article>
          ))}
        </div>
      </section>

      <section className="section-block">
        <div className="panel catalog-toggle-panel">
          <div className="catalog-toggle-row">
            <div>
              <h2 className="section-title" style={{ margin: 0 }}>
                Все сервисы НРД
              </h2>
              <p className="muted" style={{ margin: "8px 0 0" }}>
                Полный список продуктов. Три направления выше уже можно открыть в демо.
              </p>
            </div>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setCatalogOpen((v) => !v)}
            >
              {catalogOpen ? "Скрыть список" : "Показать список"}
            </button>
          </div>

          {catalogOpen &&
            grouped.map(([group, items]) => (
              <div key={group} style={{ marginTop: 20 }}>
                <h3>{group}</h3>
                <div className="catalog-list">
                  {items.map((item) => (
                    <div className="catalog-item" key={item.id}>
                      <div>
                        <strong>{item.title}</strong>
                        <p className="muted">{item.description}</p>
                      </div>
                      <div className="catalog-actions">
                        <StatusBadge status={item.demo_status} />
                        {item.demo_route ? (
                          <Link className="btn btn-secondary" to={item.demo_route}>
                            Открыть демо
                          </Link>
                        ) : (
                          <a
                            className="btn btn-secondary"
                            href={item.docs_url}
                            target="_blank"
                            rel="noreferrer"
                            onClick={() => api.track("docs_open", { service: item.id })}
                          >
                            Документация
                          </a>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
        </div>

        <div className="actions" style={{ marginTop: 16 }}>
          <a
            className="btn btn-primary"
            href={CKI_LANDING_URL}
            target="_blank"
            rel="noreferrer"
            onClick={() => api.track("access_request_click", { source: "home" })}
          >
            Запросить тестовый доступ
          </a>
        </div>
      </section>
    </div>
  );
}

function StatusBadge({ status }: { status: ServiceCatalogItem["demo_status"] }) {
  const map = {
    interactive: { cls: "ready", label: "Есть демо" },
    listed: { cls: "warn", label: "Документация" },
    external: { cls: "", label: "На сайте NSDDATA" },
  } as const;
  const item = map[status];
  return <span className={`status-pill ${item.cls}`}>{item.label}</span>;
}
