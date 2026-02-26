import type { RatingStarsProps } from '../../types/product';

/**
 * RatingStars Component
 * Displays a star rating with optional review count
 * Accessible with proper ARIA labels
 */
export const RatingStars = ({
  rating,
  maxRating = 5,
  reviewCount,
  size = 'md',
  showReviewCount = true,
  className = '',
}: RatingStarsProps) => {
  // Clamp rating between 0 and maxRating
  const normalizedRating = Math.min(Math.max(rating, 0), maxRating);
  
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-5 h-5',
    lg: 'w-6 h-6',
  };

  const textSizeClasses = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  };

  // Generate array of star states
  const stars = Array.from({ length: maxRating }, (_, index) => {
    const starValue = index + 1;
    if (normalizedRating >= starValue) {
      return 'full';
    } else if (normalizedRating > index && normalizedRating < starValue) {
      return 'half';
    }
    return 'empty';
  });

  return (
    <div 
      className={`flex items-center gap-1 ${className}`}
      role="img"
      aria-label={`Rating: ${normalizedRating} out of ${maxRating} stars${reviewCount ? `, ${reviewCount} reviews` : ''}`}
    >
      <div className="flex items-center gap-0.5">
        {stars.map((starType, index) => (
          <div key={index} className="relative">
            {starType === 'full' && (
              <svg
                className={`${sizeClasses[size]} text-yellow-400 fill-current`}
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
              </svg>
            )}
            {starType === 'half' && (
              <>
                <svg
                  className={`${sizeClasses[size]} text-gray-300 fill-current`}
                  xmlns="http://www.w3.org/2000/svg"
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
                </svg>
                <svg
                  className={`${sizeClasses[size]} text-yellow-400 fill-current absolute top-0 left-0 overflow-hidden`}
                  style={{ clipPath: 'inset(0 50% 0 0)' }}
                  xmlns="http://www.w3.org/2000/svg"
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
                </svg>
              </>
            )}
            {starType === 'empty' && (
              <svg
                className={`${sizeClasses[size]} text-gray-300 fill-current`}
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
              </svg>
            )}
          </div>
        ))}
      </div>
      
      {showReviewCount && reviewCount !== undefined && (
        <span className={`${textSizeClasses[size]} text-gray-600 ml-1`}>
          ({reviewCount})
        </span>
      )}
    </div>
  );
};
