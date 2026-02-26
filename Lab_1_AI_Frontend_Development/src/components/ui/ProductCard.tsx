import { useState } from 'react';
import type { ProductCardProps } from '../../types/product';
import { RatingStars } from './RatingStars';

/**
 * ProductCard Component
 * A responsive e-commerce product card with image, details, rating, and add to cart functionality
 * Includes hover effects, animations, and accessibility features
 */
export const ProductCard = ({ product, onAddToCart, className = '' }: ProductCardProps) => {
  const [imageLoaded, setImageLoaded] = useState(false);
  const [isAddingToCart, setIsAddingToCart] = useState(false);

  const handleAddToCart = () => {
    setIsAddingToCart(true);
    
    // Call the onAddToCart callback if provided
    if (onAddToCart) {
      onAddToCart(product);
    }

    // Reset animation state after a delay
    setTimeout(() => {
      setIsAddingToCart(false);
    }, 600);
  };

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(price);
  };

  const isOutOfStock = product.inStock === false;

  return (
    <article
      className={`
        group relative bg-white rounded-xl shadow-md overflow-hidden
        transition-all duration-300 ease-in-out
        hover:shadow-2xl hover:-translate-y-2
        focus-within:ring-2 focus-within:ring-blue-500 focus-within:ring-offset-2
        ${className}
      `}
      role="article"
      aria-label={`Product: ${product.title}`}
    >
      {/* Out of Stock Badge */}
      {isOutOfStock && (
        <div
          className="absolute top-4 right-4 z-10 bg-red-500 text-white px-3 py-1 rounded-full text-xs font-semibold shadow-lg"
          role="status"
          aria-live="polite"
        >
          Out of Stock
        </div>
      )}

      {/* Category Badge */}
      {product.category && (
        <div className="absolute top-4 left-4 z-10 bg-blue-500 text-white px-3 py-1 rounded-full text-xs font-semibold shadow-lg">
          {product.category}
        </div>
      )}

      {/* Product Image */}
      <div className="relative w-full h-64 md:h-72 bg-gray-100 overflow-hidden">
        {!imageLoaded && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
          </div>
        )}
        <img
          src={product.image}
          alt={product.title}
          className={`
            w-full h-full object-cover
            transition-all duration-500 ease-in-out
            group-hover:scale-110
            ${imageLoaded ? 'opacity-100' : 'opacity-0'}
            ${isOutOfStock ? 'grayscale opacity-60' : ''}
          `}
          onLoad={() => setImageLoaded(true)}
          loading="lazy"
        />
        
        {/* Gradient overlay on hover */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
      </div>

      {/* Product Details */}
      <div className="p-5 md:p-6 space-y-3">
        {/* Title */}
        <h3 className="text-lg md:text-xl font-bold text-gray-900 line-clamp-2 min-h-[3.5rem] group-hover:text-blue-600 transition-colors">
          {product.title}
        </h3>

        {/* Description */}
        <p className="text-sm md:text-base text-gray-600 line-clamp-2 min-h-[2.5rem]">
          {product.description}
        </p>

        {/* Rating */}
        <div className="py-2">
          <RatingStars
            rating={product.rating}
            reviewCount={product.reviewCount}
            size="md"
            showReviewCount={true}
          />
        </div>

        {/* Price and Action Row */}
        <div className="flex items-center justify-between pt-2 border-t border-gray-100">
          {/* Price */}
          <div className="flex flex-col">
            <span className="text-2xl md:text-3xl font-bold text-gray-900">
              {formatPrice(product.price)}
            </span>
            <span className="text-xs text-gray-500">Free shipping</span>
          </div>

          {/* Add to Cart Button */}
          <button
            onClick={handleAddToCart}
            disabled={isOutOfStock || isAddingToCart}
            className={`
              relative px-4 md:px-6 py-2.5 md:py-3 rounded-lg font-semibold text-sm md:text-base
              transition-all duration-300 ease-in-out
              focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
              disabled:cursor-not-allowed disabled:opacity-50
              ${
                isOutOfStock
                  ? 'bg-gray-300 text-gray-500'
                  : isAddingToCart
                  ? 'bg-green-500 text-white scale-95'
                  : 'bg-blue-600 text-white hover:bg-blue-700 hover:shadow-lg active:scale-95'
              }
            `}
            aria-label={`Add ${product.title} to cart`}
            aria-disabled={isOutOfStock}
          >
            <span className={`flex items-center gap-2 ${isAddingToCart ? 'opacity-0' : 'opacity-100'}`}>
              <svg
                className="w-5 h-5"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                xmlns="http://www.w3.org/2000/svg"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"
                />
              </svg>
              <span className="hidden sm:inline">
                {isOutOfStock ? 'Unavailable' : 'Add to Cart'}
              </span>
            </span>

            {/* Success Checkmark Animation */}
            {isAddingToCart && (
              <span className="absolute inset-0 flex items-center justify-center">
                <svg
                  className="w-6 h-6 animate-bounce"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                  xmlns="http://www.w3.org/2000/svg"
                  aria-hidden="true"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={3}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              </span>
            )}
          </button>
        </div>
      </div>

      {/* Quick View Overlay (appears on hover on desktop) */}
      <div className="hidden md:block absolute inset-0 bg-black/0 group-hover:bg-black/5 transition-colors duration-300 pointer-events-none" />
    </article>
  );
};
