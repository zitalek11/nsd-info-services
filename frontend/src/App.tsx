import { Navigate, Route, Routes, useParams } from "react-router-dom";
import { Layout } from "./components/Layout";
import { HomePage } from "./pages/HomePage";
import { ProductPage } from "./pages/ProductPage";
import { ScenarioPage } from "./pages/ScenarioPage";

function ProductRoute() {
  const params = useParams();
  // ProductPage reads productId from URL; map path segments via wrapper routes below
  return <ProductPage key={params.productId} />;
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="cki/financial-statements" element={<ScenarioPage />} />
        <Route path="cki/corporate-actions" element={<ScenarioPage />} />
        <Route path="cki/payment-calendar" element={<ScenarioPage />} />
        <Route path="cki/issuer-profile" element={<ScenarioPage />} />
        <Route path="cki/related-parties" element={<ScenarioPage />} />
        <Route path="valuation/fair-value" element={<ScenarioPage />} />
        <Route path="valuation/history" element={<ScenarioPage />} />
        <Route path="valuation/api-fields" element={<ScenarioPage />} />
        <Route path="pif/fund-card" element={<ScenarioPage />} />
        <Route path="pif/quotes" element={<ScenarioPage />} />
        <Route path=":productId" element={<ProductRoute />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
