import type { StatCardProps } from '../../types/task';

/**
 * StatCard Component
 * Displays a statistic with icon, value, and trend indicator
 * Supports dark mode and multiple color themes
 */
export const StatCard = ({
  title,
  value,
  change,
  icon,
  color = 'blue',
  trend = 'neutral',
  className = '',
}: StatCardProps) => {
  const colorClasses = {
    blue: 'bg-blue-500 text-blue-600 dark:text-blue-400',
    green: 'bg-green-500 text-green-600 dark:text-green-400',
    yellow: 'bg-yellow-500 text-yellow-600 dark:text-yellow-400',
    red: 'bg-red-500 text-red-600 dark:text-red-400',
    purple: 'bg-purple-500 text-purple-600 dark:text-purple-400',
  };

  const trendColors = {
    up: 'text-green-600 dark:text-green-400',
    down: 'text-red-600 dark:text-red-400',
    neutral: 'text-gray-600 dark:text-gray-400',
  };

  const trendIcons = {
    up: (
      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M5.293 9.707a1 1 0 010-1.414l4-4a1 1 0 011.414 0l4 4a1 1 0 01-1.414 1.414L11 7.414V15a1 1 0 11-2 0V7.414L6.707 9.707a1 1 0 01-1.414 0z" clipRule="evenodd" />
      </svg>
    ),
    down: (
      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M14.707 10.293a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 111.414-1.414L9 12.586V5a1 1 0 012 0v7.586l2.293-2.293a1 1 0 011.414 0z" clipRule="evenodd" />
      </svg>
    ),
    neutral: (
      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
      </svg>
    ),
  };

  return (
    <div
      className={`
        bg-white dark:bg-gray-800 rounded-xl shadow-md 
        border border-gray-200 dark:border-gray-700
        p-6 transition-all duration-300
        hover:shadow-xl hover:-translate-y-1
        ${className}
      `}
    >
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-lg bg-opacity-10 ${colorClasses[color]}`}>
          <div className="w-6 h-6">{icon}</div>
        </div>
        {change !== undefined && (
          <div className={`flex items-center gap-1 text-sm font-semibold ${trendColors[trend]}`}>
            {trendIcons[trend]}
            <span>{Math.abs(change)}%</span>
          </div>
        )}
      </div>
      
      <h3 className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
        {title}
      </h3>
      
      <p className="text-3xl font-bold text-gray-900 dark:text-white">
        {value}
      </p>
    </div>
  );
};
