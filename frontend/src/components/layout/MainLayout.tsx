
import { Sidebar } from './Sidebar';
import { Outlet } from 'react-router-dom';
import { BotMessageSquare } from 'lucide-react';
import { motion } from 'framer-motion';

export const MainLayout = () => {
  return (
    <div className="flex h-screen w-full overflow-hidden bg-[#0a0a0f]">
      {/* Background ambient light */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-primary/20 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute bottom-[-20%] right-[-10%] w-[40%] h-[40%] bg-secondary/20 blur-[120px] rounded-full pointer-events-none" />

      <Sidebar />
      
      <main className="flex-1 h-full overflow-y-auto relative z-10 px-8 py-8">
        <div className="max-w-6xl mx-auto">
          <Outlet />
        </div>
      </main>

      {/* Floating AI Assistant Button */}
      <motion.button 
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        className="fixed bottom-8 right-8 w-14 h-14 rounded-full bg-gradient-to-r from-primary to-secondary shadow-[0_0_30px_rgba(99,102,241,0.5)] flex items-center justify-center text-white z-50 hover:shadow-[0_0_40px_rgba(99,102,241,0.8)] transition-shadow cursor-pointer"
      >
        <BotMessageSquare className="w-6 h-6" />
      </motion.button>
    </div>
  );
};
