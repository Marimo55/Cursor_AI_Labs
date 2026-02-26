import type { ReactNode } from 'react';

interface CardProps {
  children: ReactNode;
  className?: string;
}

export const Card = ({ children, className = '' }: CardProps) => {
  return (
    <div className={`bg-gray-800 rounded-lg p-6 shadow-lg ${className}`}>
      {children}
    </div>
  );
};
