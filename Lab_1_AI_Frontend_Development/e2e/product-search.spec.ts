import { test, expect } from '@playwright/test';

const PRODUCT_SEARCH_URL = '/exercise5';

test.describe('Product Search - Search with valid query', () => {
  test('displays results when searching for a valid product', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);
    await expect(page.getByPlaceholder('Search products...')).toBeVisible({ timeout: 10000 });

    await page.getByPlaceholder('Search products...').fill('Wireless');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByTestId('product-grid')).toBeVisible();
    await expect(page.getByTestId('product-card-1')).toBeVisible();
    await expect(page.getByRole('article', { name: /Wireless Bluetooth Headphones/i })).toBeVisible();
  });

  test('search filters products by title', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('Keyboard');
    await page.getByRole('button', { name: 'Search' }).click();

    const productGrid = page.getByTestId('product-grid');
    await expect(productGrid).toBeVisible();
    await expect(page.getByRole('article', { name: /Mechanical Gaming Keyboard/i })).toBeVisible();
  });
});

test.describe('Product Search - Search with no results', () => {
  test('displays empty state when search returns no results', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('xyznonexistent123');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByTestId('empty-results')).toBeVisible();
    await expect(page.getByText('No products found matching your criteria.')).toBeVisible();
  });

  test('clear filters button appears in empty state', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('nonexistentproductxyz');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByRole('button', { name: 'Clear filters' })).toBeVisible();
  });
});

test.describe('Product Search - Apply single filter', () => {
  test('filters by category', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Filter by category').selectOption('Electronics');

    await expect(page.getByTestId('product-grid')).toBeVisible();
    const products = page.getByTestId(/product-card-/);
    await expect(products.first()).toBeVisible();
    await expect(page.getByRole('article', { name: /Wireless Bluetooth Headphones/i })).toBeVisible();
  });

  test('filters by price range', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Filter by price range').selectOption('0-100');

    await expect(page.getByTestId('product-grid')).toBeVisible();
    await expect(page.getByRole('article', { name: /Portable Power Bank/i })).toBeVisible();
  });
});

test.describe('Product Search - Apply multiple filters', () => {
  test('combines search, category, and price filters', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('Wireless');
    await page.getByLabel('Filter by category').selectOption('Electronics');
    await page.getByLabel('Filter by price range').selectOption('100-200');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByTestId('product-grid')).toBeVisible();
    await expect(page.getByRole('article', { name: /Wireless Bluetooth Headphones/i })).toBeVisible();
  });
});

test.describe('Product Search - Clear all filters', () => {
  test('clear all filters resets search and filters', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('test');
    await page.getByLabel('Filter by category').selectOption('Gaming');
    await page.getByLabel('Filter by price range').selectOption('100-200');

    await page.getByTestId('clear-filters').click();

    await expect(page.getByPlaceholder('Search products...')).toHaveValue('');
    await expect(page.getByLabel('Filter by category')).toHaveValue('All');
    await expect(page.getByLabel('Filter by price range')).toHaveValue('all');
  });

  test('clear filters button appears when filters are active', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await expect(page.getByTestId('clear-filters')).not.toBeVisible();

    await page.getByPlaceholder('Search products...').fill('a');
    await expect(page.getByTestId('clear-filters')).toBeVisible();
  });
});

test.describe('Product Search - Pagination navigation', () => {
  test('displays pagination when more than one page of results', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await expect(page.getByTestId('pagination')).toBeVisible();
    await expect(page.getByTestId('pagination-info')).toContainText('Page 1');
  });

  test('navigates to next page', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByTestId('pagination-next').click();

    await expect(page.getByTestId('pagination-info')).toContainText('Page 2');
  });

  test('navigates to previous page', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByTestId('pagination-next').click();
    await expect(page.getByTestId('pagination-info')).toContainText('Page 2');

    await page.getByTestId('pagination-prev').click();
    await expect(page.getByTestId('pagination-info')).toContainText('Page 1');
  });

  test('previous button disabled on first page', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await expect(page.getByTestId('pagination-prev')).toBeDisabled();
  });

  test('next button disabled on last page', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByTestId('pagination-next').click();
    await page.getByTestId('pagination-next').click();
    await page.getByTestId('pagination-next').click();

    await expect(page.getByTestId('pagination-info')).toContainText('Page 4');
    await expect(page.getByTestId('pagination-next')).toBeDisabled();
  });
});

test.describe('Product Search - Sort by different criteria', () => {
  test('sorts by price low to high', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Sort by').selectOption('price-asc');

    await expect(page.getByTestId('product-grid')).toBeVisible();
    await expect(page.getByRole('article', { name: /Portable Power Bank/i })).toBeVisible();
  });

  test('sorts by price high to low', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Sort by').selectOption('price-desc');

    await expect(page.getByRole('article', { name: /4K Drone with Camera/i })).toBeVisible();
  });

  test('sorts by name A-Z', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Sort by').selectOption('name');

    await expect(page.getByTestId('product-grid')).toBeVisible();
    const firstCard = page.getByTestId(/product-card-/).first();
    await expect(firstCard).toBeVisible();
  });

  test('sorts by rating', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Sort by').selectOption('rating');

    await expect(page.getByTestId('product-grid')).toBeVisible();
    await expect(page.getByRole('article', { name: /Professional Camera Lens/i })).toBeVisible();
  });
});

test.describe('Product Search - Error handling', () => {
  test('displays error state when error is triggered', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('trigger-error');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByTestId('error-state')).toBeVisible();
    await expect(page.getByText('Something went wrong. Please try again later.')).toBeVisible();
  });

  test('error state has try again button', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('trigger-error');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
  });

  test('try again clears error state', async ({ page }) => {
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByPlaceholder('Search products...').fill('trigger-error');
    await page.getByRole('button', { name: 'Search' }).click();

    await expect(page.getByTestId('error-state')).toBeVisible();

    await page.getByRole('button', { name: 'Try again' }).click();

    await expect(page.getByTestId('error-state')).not.toBeVisible();
    await expect(page.getByTestId('product-grid')).toBeVisible();
  });
});

test.describe('Product Search - Viewport responsiveness', () => {
  test('search input is visible on mobile viewport', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto(PRODUCT_SEARCH_URL);

    await expect(page.getByPlaceholder('Search products...')).toBeVisible();
  });

  test('filters work on tablet viewport', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto(PRODUCT_SEARCH_URL);

    await page.getByLabel('Filter by category').selectOption('Electronics');
    await expect(page.getByTestId('product-grid')).toBeVisible();
  });
});
