import { useState, useMemo } from "react";
import { ProductCard } from "../components/ui";
import {
  searchProducts,
  PRODUCTS_PER_PAGE,
  CATEGORIES,
  SORT_OPTIONS,
} from "../data/searchProducts";

const PRICE_RANGES = [
  { value: "all", label: "All Prices", min: 0, max: Infinity },
  { value: "0-100", label: "Under $100", min: 0, max: 100 },
  { value: "100-200", label: "$100 - $200", min: 100, max: 200 },
  { value: "200-400", label: "$200 - $400", min: 200, max: 400 },
  { value: "400+", label: "$400+", min: 400, max: Infinity },
];

/**
 * Product Search Page
 * Search, filter by category, price range, sort, and pagination
 * Supports empty results and error states for E2E testing
 */
export const ProductSearch = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [category, setCategory] = useState("All");
  const [priceRange, setPriceRange] = useState("all");
  const [sortBy, setSortBy] = useState("relevance");
  const [currentPage, setCurrentPage] = useState(1);

  const priceRangeConfig = PRICE_RANGES.find((r) => r.value === priceRange) ?? PRICE_RANGES[0];

  const { filteredProducts, totalPages, hasError, isEmpty } = useMemo(() => {
    // Simulate error state when user searches for "trigger-error"
    if (searchQuery.toLowerCase().trim() === "trigger-error") {
      return {
        filteredProducts: [],
        totalPages: 0,
        hasError: true,
        isEmpty: false,
      };
    }

    let results = [...searchProducts];

    // Search filter
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase().trim();
      results = results.filter(
        (p) =>
          p.title.toLowerCase().includes(query) ||
          (p.description?.toLowerCase().includes(query) ?? false) ||
          (p.category?.toLowerCase().includes(query) ?? false)
      );
    }

    // Category filter
    if (category !== "All") {
      results = results.filter((p) => p.category === category);
    }

    // Price range filter
    results = results.filter(
      (p) => p.price >= priceRangeConfig.min && p.price < priceRangeConfig.max
    );

    // Sort
    const sorted = [...results].sort((a, b) => {
      switch (sortBy) {
        case "price-asc":
          return a.price - b.price;
        case "price-desc":
          return b.price - a.price;
        case "name":
          return a.title.localeCompare(b.title);
        case "rating":
          return (b.rating ?? 0) - (a.rating ?? 0);
        default:
          return 0;
      }
    });

    const total = sorted.length;
    const totalPages = Math.ceil(total / PRODUCTS_PER_PAGE) || 1;
    const start = (currentPage - 1) * PRODUCTS_PER_PAGE;
    const paginated = sorted.slice(start, start + PRODUCTS_PER_PAGE);

    return {
      filteredProducts: paginated,
      totalPages,
      hasError: false,
      isEmpty: total === 0,
    };
  }, [searchQuery, category, priceRange, sortBy, currentPage, priceRangeConfig]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setCurrentPage(1);
  };

  const clearFilters = () => {
    setSearchQuery("");
    setCategory("All");
    setPriceRange("all");
    setSortBy("relevance");
    setCurrentPage(1);
  };

  const hasActiveFilters =
    searchQuery.trim() || category !== "All" || priceRange !== "all";

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
      <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
            Product Search
          </h1>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-0.5">
            Search, filter, and browse products
          </p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Search & Filters */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md border border-gray-200 dark:border-gray-700 p-6 mb-8">
          <form onSubmit={handleSearch} className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1">
                <label htmlFor="search-input" className="sr-only">
                  Search products
                </label>
                <input
                  id="search-input"
                  type="text"
                  value={searchQuery}
                  onChange={(e) => {
                    setSearchQuery(e.target.value);
                    setCurrentPage(1);
                  }}
                  placeholder="Search products..."
                  className="w-full px-4 py-2.5 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  aria-label="Search products"
                />
              </div>
              <button
                type="submit"
                className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg transition-colors"
              >
                Search
              </button>
            </div>

            <div className="flex flex-wrap gap-4 items-center">
              <div>
                <label htmlFor="category-filter" className="sr-only">
                  Filter by category
                </label>
                <select
                  id="category-filter"
                  value={category}
                  onChange={(e) => {
                    setCategory(e.target.value);
                    setCurrentPage(1);
                  }}
                  className="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500"
                  aria-label="Filter by category"
                >
                  {CATEGORIES.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="price-filter" className="sr-only">
                  Filter by price range
                </label>
                <select
                  id="price-filter"
                  value={priceRange}
                  onChange={(e) => {
                    setPriceRange(e.target.value);
                    setCurrentPage(1);
                  }}
                  className="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500"
                  aria-label="Filter by price range"
                >
                  {PRICE_RANGES.map((r) => (
                    <option key={r.value} value={r.value}>
                      {r.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="sort-select" className="sr-only">
                  Sort by
                </label>
                <select
                  id="sort-select"
                  value={sortBy}
                  onChange={(e) => {
                    setSortBy(e.target.value);
                    setCurrentPage(1);
                  }}
                  className="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500"
                  aria-label="Sort by"
                >
                  {SORT_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>

              {hasActiveFilters && (
                <button
                  type="button"
                  onClick={clearFilters}
                  className="px-4 py-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white font-medium"
                  data-testid="clear-filters"
                >
                  Clear all filters
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Error State */}
        {hasError && (
          <div
            role="alert"
            data-testid="error-state"
            className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl p-6 text-center"
          >
            <p className="text-red-700 dark:text-red-400 font-semibold">
              Something went wrong. Please try again later.
            </p>
            <p className="text-red-600 dark:text-red-500 text-sm mt-2">
              Error loading search results.
            </p>
            <button
              onClick={clearFilters}
              className="mt-4 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg"
            >
              Try again
            </button>
          </div>
        )}

        {/* Empty Results */}
        {!hasError && isEmpty && (
          <div
            data-testid="empty-results"
            className="bg-white dark:bg-gray-800 rounded-xl shadow-md border border-gray-200 dark:border-gray-700 p-12 text-center"
          >
            <p className="text-gray-600 dark:text-gray-400 font-medium">
              No products found matching your criteria.
            </p>
            <button
              onClick={clearFilters}
              className="mt-4 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
            >
              Clear filters
            </button>
          </div>
        )}

        {/* Results */}
        {!hasError && !isEmpty && (
          <>
            <div
              className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
              role="list"
              aria-label="Product list"
              data-testid="product-grid"
            >
              {filteredProducts.map((product) => (
                <div key={product.id} data-testid={`product-card-${product.id}`}>
                  <ProductCard product={product} />
                </div>
              ))}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <nav
                className="mt-8 flex justify-center gap-2"
                aria-label="Pagination"
                data-testid="pagination"
              >
                <button
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                  className="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 dark:hover:bg-gray-700"
                  aria-label="Previous page"
                  data-testid="pagination-prev"
                >
                  Previous
                </button>
                <span className="px-4 py-2 text-gray-700 dark:text-gray-300" data-testid="pagination-info">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  disabled={currentPage === totalPages}
                  className="px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50 dark:hover:bg-gray-700"
                  aria-label="Next page"
                  data-testid="pagination-next"
                >
                  Next
                </button>
              </nav>
            )}
          </>
        )}
      </main>
    </div>
  );
};
