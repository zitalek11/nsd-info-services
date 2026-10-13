import type {
  AccessRequestInfo,
  Product,
  ScenarioMeta,
  ScenarioRunResult,
  ServiceCatalogItem,
} from "../types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
  });
  if (!res.ok) {
    let detail = "Ошибка запроса";
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* ignore */
    }
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return res.json() as Promise<T>;
}

export const api = {
  products: () => request<Product[]>("/api/products"),
  serviceCatalog: () => request<ServiceCatalogItem[]>("/api/service-catalog"),
  product: (id: string) => request<Product>(`/api/products/${id}`),
  scenarios: (product?: string) =>
    request<ScenarioMeta[]>(product ? `/api/scenarios?product=${product}` : "/api/scenarios"),
  scenario: (id: string) => request<ScenarioMeta>(`/api/scenarios/${id}`),
  run: (id: string, params: Record<string, string>, mock = false) =>
    request<ScenarioRunResult>(`/api/scenarios/${id}/run?mock=${mock ? "true" : "false"}`, {
      method: "POST",
      body: JSON.stringify({ params }),
    }),
  access: (product?: string) =>
    request<AccessRequestInfo>(product ? `/api/access-request?product=${product}` : "/api/access-request"),
  track: (event: string, meta: Record<string, unknown> = {}) =>
    request("/api/analytics/event", {
      method: "POST",
      body: JSON.stringify({ event, meta, path: window.location.pathname }),
    }).catch(() => undefined),
};
