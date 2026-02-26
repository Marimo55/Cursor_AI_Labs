import type { Product } from '../types/product';

/**
 * Extended product data for Product Search page
 * Includes more products for pagination testing
 */
export const searchProducts: Product[] = [
  { id: 1, title: 'Wireless Bluetooth Headphones', description: 'Premium noise-cancelling headphones.', price: 199.99, image: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&h=500&fit=crop', rating: 4.5, reviewCount: 342, category: 'Electronics', inStock: true },
  { id: 2, title: 'Smart Watch Pro', description: 'Advanced fitness tracking.', price: 349.99, image: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&h=500&fit=crop', rating: 4.8, reviewCount: 567, category: 'Wearables', inStock: true },
  { id: 3, title: 'Professional Camera Lens', description: '50mm f/1.8 prime lens.', price: 449.99, image: 'https://images.unsplash.com/photo-1606913084603-3e7702b01627?w=500&h=500&fit=crop', rating: 4.9, reviewCount: 128, category: 'Photography', inStock: true },
  { id: 4, title: 'Ergonomic Office Chair', description: 'Premium mesh office chair.', price: 299.99, image: 'https://images.unsplash.com/photo-1580480055273-228ff5388ef8?w=500&h=500&fit=crop', rating: 4.6, reviewCount: 234, category: 'Furniture', inStock: false },
  { id: 5, title: 'Mechanical Gaming Keyboard', description: 'RGB backlit mechanical keyboard.', price: 129.99, image: 'https://images.unsplash.com/photo-1595225476474-87563907a212?w=500&h=500&fit=crop', rating: 4.7, reviewCount: 892, category: 'Gaming', inStock: true },
  { id: 6, title: 'Portable Power Bank', description: '20,000mAh power bank.', price: 49.99, image: 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=500&h=500&fit=crop', rating: 4.3, reviewCount: 456, category: 'Accessories', inStock: true },
  { id: 7, title: '4K Drone with Camera', description: 'Professional drone with 4K camera.', price: 799.99, image: 'https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=500&h=500&fit=crop', rating: 4.4, reviewCount: 167, category: 'Electronics', inStock: true },
  { id: 8, title: 'Leather Laptop Bag', description: 'Genuine leather messenger bag.', price: 159.99, image: 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop', rating: 4.8, reviewCount: 289, category: 'Accessories', inStock: true },
  { id: 9, title: 'Portable Bluetooth Speaker', description: 'Waterproof wireless speaker.', price: 79.99, image: 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=500&h=500&fit=crop', rating: 4.5, reviewCount: 623, category: 'Audio', inStock: true },
  { id: 10, title: 'Wireless Mouse', description: 'Ergonomic wireless mouse.', price: 59.99, image: 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&h=500&fit=crop', rating: 4.6, reviewCount: 412, category: 'Electronics', inStock: true },
  { id: 11, title: 'USB-C Monitor', description: '27-inch 4K USB-C monitor.', price: 499.99, image: 'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=500&h=500&fit=crop', rating: 4.7, reviewCount: 198, category: 'Electronics', inStock: true },
  { id: 12, title: 'Fitness Tracker Band', description: 'Lightweight fitness tracker.', price: 89.99, image: 'https://images.unsplash.com/photo-1576243345690-4e4b79b63288?w=500&h=500&fit=crop', rating: 4.2, reviewCount: 534, category: 'Wearables', inStock: true },
  { id: 13, title: 'Standing Desk', description: 'Electric height adjustable desk.', price: 399.99, image: 'https://images.unsplash.com/photo-1518455027359-f3f8164ba6bd?w=500&h=500&fit=crop', rating: 4.8, reviewCount: 267, category: 'Furniture', inStock: true },
  { id: 14, title: 'Gaming Mouse Pad', description: 'Extended RGB mouse pad.', price: 34.99, image: 'https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=500&h=500&fit=crop', rating: 4.4, reviewCount: 789, category: 'Gaming', inStock: true },
  { id: 15, title: 'Phone Stand', description: 'Adjustable aluminum phone stand.', price: 24.99, image: 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=500&h=500&fit=crop', rating: 4.1, reviewCount: 312, category: 'Accessories', inStock: true },
  { id: 16, title: 'Noise Cancelling Earbuds', description: 'True wireless earbuds.', price: 149.99, image: 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=500&h=500&fit=crop', rating: 4.6, reviewCount: 445, category: 'Audio', inStock: true },
  { id: 17, title: 'Webcam HD', description: '1080p streaming webcam.', price: 99.99, image: 'https://images.unsplash.com/photo-1587826080692-f439cd0b70da?w=500&h=500&fit=crop', rating: 4.5, reviewCount: 223, category: 'Electronics', inStock: true },
  { id: 18, title: 'Desk Lamp LED', description: 'Smart LED desk lamp.', price: 69.99, image: 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=500&h=500&fit=crop', rating: 4.3, reviewCount: 156, category: 'Furniture', inStock: true },
  { id: 19, title: 'Laptop Stand', description: 'Aluminum laptop riser.', price: 45.99, image: 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&h=500&fit=crop', rating: 4.5, reviewCount: 378, category: 'Accessories', inStock: true },
  { id: 20, title: 'Tablet Case', description: 'Protective tablet case.', price: 39.99, image: 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=500&h=500&fit=crop', rating: 4.0, reviewCount: 201, category: 'Accessories', inStock: true },
];

export const PRODUCTS_PER_PAGE = 5;
export const CATEGORIES = ['All', 'Electronics', 'Wearables', 'Photography', 'Furniture', 'Gaming', 'Accessories', 'Audio'] as const;
export const SORT_OPTIONS = [
  { value: 'relevance', label: 'Relevance' },
  { value: 'price-asc', label: 'Price: Low to High' },
  { value: 'price-desc', label: 'Price: High to Low' },
  { value: 'name', label: 'Name A-Z' },
  { value: 'rating', label: 'Rating' },
] as const;
