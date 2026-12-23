
import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Dashboard from "./pages/Dashboard";
import ProductAnalysis from "./pages/ProductAnalysis";
import SellerAnalysis from "./pages/SellerAnalysis";
import ConnectivityAnalysis from "./pages/ConnectivityAnalysis";
import NetworkExplorerPage from "./pages/NetworkExplorerPage";
import "./App.css";

const API = "http://127.0.0.1:5000";

const PAGE_INFO = {
  dashboard: {
    title: "Market Overview",
    subtitle: "Explore your e-commerce network and market insights.",
    breadcrumb: "Workspace / Dashboard"
  },
  products: {
    title: "Product Analysis",
    subtitle: "Understand product demand and category performance.",
    breadcrumb: "Workspace / Product Analysis"
  },
  sellers: {
    title: "Seller Analysis",
    subtitle: "Search sellers and inspect their market connections.",
    breadcrumb: "Workspace / Seller Analysis"
  },
  connectivity: {
    title: "Connectivity Analysis",
    subtitle: "Understand how entities are connected in the market graph.",
    breadcrumb: "Workspace / Connectivity"
  },
  explorer: {
    title: "Network Explorer",
    subtitle: "Explore relationships between buyers, sellers and products.",
    breadcrumb: "Workspace / Network Explorer"
  }
};

function getPageFromHash() {
  const key = window.location.hash.replace("#", "");
  return PAGE_INFO[key] ? key : "dashboard";
}

export default function App() {
  const [page, setPage] = useState(getPageFromHash);
  const [stats, setStats] = useState(null);
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const onHashChange = () => setPage(getPageFromHash());
    window.addEventListener("hashchange", onHashChange);

    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  useEffect(() => {
    let mounted = true;

    async function loadDashboard() {
      try {
        const responses = await Promise.all([
          fetch(`${API}/api/statistics`),
          fetch(`${API}/api/product-demand`),
          fetch(`${API}/api/category-demand`)
        ]);

        if (responses.some((response) => !response.ok)) {
          throw new Error("Unable to load data from the Flask API.");
        }

        const [statsData, productsData, categoriesData] =
          await Promise.all(responses.map((response) => response.json()));

        if (mounted) {
          setStats(statsData);
          setProducts(productsData);
          setCategories(categoriesData);
        }
      } catch (err) {
        if (mounted) {
          setError(
            "Cannot connect to Flask API. Check that the backend is running at 127.0.0.1:5000."
          );
        }
      } finally {
        if (mounted) setLoading(false);
      }
    }

    loadDashboard();

    return () => {
      mounted = false;
    };
  }, []);

  const navigate = (nextPage) => {
    window.location.hash = nextPage;
    setPage(nextPage);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const pageInfo = PAGE_INFO[page] || PAGE_INFO.dashboard;

  return (
    <div className="app-layout">
      <Sidebar activePage={page} onNavigate={navigate} />

      <main className="main-content">
        <Header
          title={pageInfo.title}
          subtitle={pageInfo.subtitle}
          breadcrumb={pageInfo.breadcrumb}
        />

        {loading && (
          <div className="message">Loading TradeGraph data...</div>
        )}

        {!loading && error && (
          <div className="error-message">{error}</div>
        )}

        {!loading && !error && stats && (
          <div className="page-content">
            {page === "dashboard" && (
              <Dashboard stats={stats} />
            )}

            {page === "products" && (
              <ProductAnalysis
                products={products}
                categories={categories}
              />
            )}

            {page === "sellers" && <SellerAnalysis />}

            {page === "connectivity" && (
              <ConnectivityAnalysis stats={stats} />
            )}

            {page === "explorer" && <NetworkExplorerPage />}
          </div>
        )}
      </main>
    </div>
  );
}
