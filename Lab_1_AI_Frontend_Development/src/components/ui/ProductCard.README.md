# ProductCard Component Documentation

## Overview

The `ProductCard` component is a fully-featured, responsive e-commerce product card built with React, TypeScript, and Tailwind CSS. It displays product information including image, title, description, rating, price, and includes an "Add to Cart" button with smooth animations and accessibility features.

## Features

### ✨ Core Features
- **Product Display**: Image, title, description, price, category badge
- **Star Rating System**: Using the `RatingStars` component
- **Add to Cart**: Interactive button with loading state and success animation
- **Stock Status**: Visual indicator for out-of-stock items
- **Responsive Design**: Optimized for mobile, tablet, and desktop
- **Image Loading**: Skeleton loader while images load
- **Price Formatting**: Automatic currency formatting

### 🎨 Visual Effects
- **Hover Animations**: Card lifts on hover with shadow effect
- **Image Zoom**: Product image scales on hover
- **Button Feedback**: Success checkmark animation when adding to cart
- **Gradient Overlay**: Subtle gradient appears on image hover
- **Smooth Transitions**: All animations use CSS transitions

### ♿ Accessibility Features
- **ARIA Labels**: All interactive elements have proper labels
- **Keyboard Navigation**: Full keyboard support with focus indicators
- **Screen Reader Support**: Product information is properly announced
- **Semantic HTML**: Uses `<article>` for proper document structure
- **Focus Management**: Clear focus indicators for keyboard users
- **Status Updates**: Real-time announcements for stock status

## Components

### ProductCard

Main component that displays a single product.

#### Props

```typescript
interface ProductCardProps {
  product: Product;           // Product data object (required)
  onAddToCart?: (product: Product) => void;  // Callback when adding to cart
  className?: string;         // Additional CSS classes
}
```

#### Product Interface

```typescript
interface Product {
  id: string | number;        // Unique identifier
  title: string;              // Product name
  description: string;        // Product description
  price: number;              // Price in dollars
  image: string;              // Image URL
  rating: number;             // Rating 0-5
  reviewCount?: number;       // Number of reviews
  category?: string;          // Product category
  inStock?: boolean;          // Stock availability
}
```

### RatingStars

Displays a star rating with optional review count.

#### Props

```typescript
interface RatingStarsProps {
  rating: number;             // Rating 0-5 (required)
  maxRating?: number;         // Maximum rating (default: 5)
  reviewCount?: number;       // Number of reviews
  size?: 'sm' | 'md' | 'lg'; // Star size (default: 'md')
  showReviewCount?: boolean;  // Show review count (default: true)
  className?: string;         // Additional CSS classes
}
```

## Usage Examples

### Basic Usage

```tsx
import { ProductCard } from './components/ui';
import { Product } from './types/product';

const product: Product = {
  id: 1,
  title: 'Wireless Headphones',
  description: 'Premium noise-cancelling headphones',
  price: 199.99,
  image: 'https://example.com/headphones.jpg',
  rating: 4.5,
  reviewCount: 342,
  category: 'Electronics',
  inStock: true,
};

function MyComponent() {
  const handleAddToCart = (product: Product) => {
    console.log('Added to cart:', product);
    // Your cart logic here
  };

  return (
    <ProductCard 
      product={product} 
      onAddToCart={handleAddToCart}
    />
  );
}
```

### Grid Layout

```tsx
import { ProductCard } from './components/ui';
import { mockProducts } from './data/mockProducts';

function ProductGrid() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {mockProducts.map((product) => (
        <ProductCard 
          key={product.id} 
          product={product}
          onAddToCart={(p) => console.log('Added:', p.title)}
        />
      ))}
    </div>
  );
}
```

### With Custom Styling

```tsx
<ProductCard 
  product={product}
  onAddToCart={handleAddToCart}
  className="border-2 border-blue-500"
/>
```

### RatingStars Standalone

```tsx
import { RatingStars } from './components/ui';

function ReviewSection() {
  return (
    <div>
      <h3>Customer Rating</h3>
      <RatingStars 
        rating={4.5} 
        reviewCount={128}
        size="lg"
        showReviewCount={true}
      />
    </div>
  );
}
```

## Responsive Breakpoints

The component adapts to different screen sizes:

- **Mobile (<640px)**: Single column, stacked layout, smaller text
- **Tablet (640px-1024px)**: Adjusted padding, medium text sizes
- **Desktop (>1024px)**: Full features, larger images, hover effects

## Customization

### Tailwind Classes

The component uses Tailwind CSS classes that can be customized via the `className` prop or by modifying the component directly.

### Color Scheme

Default colors used:
- **Primary**: Blue (bg-blue-600, hover:bg-blue-700)
- **Success**: Green (bg-green-500)
- **Warning**: Red (bg-red-500)
- **Stars**: Yellow (text-yellow-400)

### Animation Timing

All transitions use `duration-300` (300ms) for smooth animations. You can customize this in the component code.

## State Management

The component manages internal state for:
- `imageLoaded`: Tracks image loading status
- `isAddingToCart`: Manages button animation state

External state (cart management) should be handled by the parent component via the `onAddToCart` callback.

## Performance Considerations

1. **Image Lazy Loading**: Uses `loading="lazy"` attribute
2. **CSS Transitions**: Hardware-accelerated transforms
3. **Optimized Animations**: Uses transform and opacity only
4. **Conditional Rendering**: Shows loading state only when needed

## Accessibility Compliance

The component follows WCAG 2.1 Level AA guidelines:

- ✅ Keyboard navigable
- ✅ Screen reader compatible
- ✅ Sufficient color contrast
- ✅ Focus indicators
- ✅ Semantic HTML
- ✅ ARIA labels and roles
- ✅ Status announcements

## Browser Support

- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support
- Mobile browsers: ✅ Full support

## Testing Recommendations

### Unit Tests

```typescript
// Example test cases
- Renders product information correctly
- Calls onAddToCart when button clicked
- Disables button when out of stock
- Shows loading spinner before image loads
- Displays category badge when provided
- Formats price correctly
```

### Integration Tests

```typescript
// Example test cases
- Multiple cards render in grid layout
- Cart state updates when adding items
- Notifications appear after adding to cart
- Responsive layout changes at breakpoints
```

### Accessibility Tests

```typescript
// Example test cases
- Can navigate with keyboard only
- Screen reader announces all information
- Focus visible on all interactive elements
- ARIA labels are present and correct
```

## Related Files

- `src/components/ui/ProductCard.tsx` - Main component
- `src/components/ui/RatingStars.tsx` - Rating component
- `src/types/product.ts` - TypeScript interfaces
- `src/data/mockProducts.ts` - Sample data
- `src/pages/ProductShowcase.tsx` - Demo page

## License

MIT
