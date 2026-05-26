
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Calendar, TrendingUp, Sparkles, Settings } from 'lucide-react';
import { cn } from '../../utils/cn';

const navItems = [
  { icon: LayoutDashboard, label: 'Dashboard', path: '/' },
  { icon: Calendar, label: 'Study Planner', path: '/planner' },
  { icon: TrendingUp, label: 'Progress Tracker', path: '/progress' },
  { icon: Sparkles, label: 'AI Insights', path: '/insights' },
  { icon: Settings, label: 'Settings', path: '/settings' },
];

export const Sidebar = () => {
  return (
    <aside className="w-64 h-screen border-r border-white/10 bg-surface/50 backdrop-blur-xl flex flex-col pt-8 relative z-20">
      <div className="px-6 mb-12">
        <h2 className="text-2xl font-bold text-gradient flex items-center gap-2">
          <Sparkles className="w-6 h-6 text-primary" />
          Study AI
        </h2>
      </div>
      
      <nav className="flex-1 px-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 group",
                isActive 
                  ? "bg-primary/10 text-primary border border-primary/20 shadow-[0_0_15px_rgba(99,102,241,0.1)]" 
                  : "text-gray-400 hover:text-white hover:bg-white/5 border border-transparent"
              )
            }
          >
            <item.icon className="w-5 h-5 transition-transform group-hover:scale-110" />
            <span className="font-medium">{item.label}</span>
          </NavLink>
        ))}
      </nav>
      
      <div className="p-4 border-t border-white/10">
        <div className="flex items-center gap-3 px-4 py-3 rounded-xl bg-white/5 border border-white/10">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-primary to-secondary flex items-center justify-center text-sm font-bold shadow-lg">
            S
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-white">Student</p>
            <p className="text-xs text-gray-400">Pro Plan</p>
          </div>
        </div>
      </div>
    </aside>
  );
};
