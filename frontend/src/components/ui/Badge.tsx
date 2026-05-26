import React from 'react';
import { cn } from '../../utils/cn';

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'success' | 'warning' | 'info';
}

export const Badge = ({ variant = 'default', className, children, ...props }: BadgeProps) => {
  const variants = {
    default: "bg-white/10 text-gray-300 border border-white/10",
    success: "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20",
    warning: "bg-amber-500/10 text-amber-400 border border-amber-500/20",
    info: "bg-blue-500/10 text-blue-400 border border-blue-500/20",
  };

  return (
    <span className={cn("px-3 py-1 text-xs font-medium rounded-full", variants[variant], className)} {...props}>
      {children}
    </span>
  );
};
