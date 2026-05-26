import React from 'react';
import { cn } from '../../utils/cn';

export const Card = ({ className, children, ...props }: React.HTMLAttributes<HTMLDivElement>) => {
  return (
    <div className={cn('glass-card p-6 rounded-2xl', className)} {...props}>
      <div className="relative z-10 h-full">{children}</div>
    </div>
  );
};
