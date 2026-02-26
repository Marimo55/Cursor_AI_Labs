/**
 * Product interface for e-commerce application
 */
export interface Product {
  id: string | number;
  title: string;
  description: string;
  price: number;
  image: string;
  rating: number; // 0-5 scale
  reviewCount?: number;
  category?: string;
  inStock?: boolean;
}

/**
 * Props for ProductCard component
 */
export interface ProductCardProps {
  product: Product;
  onAddToCart?: (product: Product) => void;
  className?: string;
}

/**
 * Props for RatingStars component
 */
export interface RatingStarsProps {
  rating: number; // 0-5 scale
  maxRating?: number;
  reviewCount?: number;
  size?: 'sm' | 'md' | 'lg';
  showReviewCount?: boolean;
  className?: string;
}
