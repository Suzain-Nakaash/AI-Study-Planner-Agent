
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { mockStudyPlan } from '../data/mockData';
import { Calendar as CalendarIcon, CheckCircle2, Circle, Clock, MoreHorizontal, Download, Share2 } from 'lucide-react';
import { motion } from 'framer-motion';

export const StudyPlanView = () => {
  return (
    <div className="space-y-8 pb-10">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
            <CalendarIcon className="w-8 h-8 text-primary" />
            Your AI Study Plan
          </h1>
          <p className="text-gray-400">Generated specifically for your goals and learning style.</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline"><Share2 className="w-4 h-4" /> Share</Button>
          <Button><Download className="w-4 h-4" /> Export to Calendar</Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {mockStudyPlan.map((item, index) => (
          <motion.div
            key={item.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="h-full"
          >
            <Card className="h-full flex flex-col hover:-translate-y-2 transition-transform duration-300">
              <div className="flex justify-between items-start mb-4">
                <Badge variant={
                  item.status === 'completed' ? 'success' : 
                  item.status === 'in-progress' ? 'warning' : 'default'
                }>
                  {item.day}
                </Badge>
                <button className="text-gray-500 hover:text-white transition-colors">
                  <MoreHorizontal className="w-5 h-5" />
                </button>
              </div>

              <h3 className="text-xl font-bold mb-2">{item.subject}</h3>
              
              <div className="flex items-center gap-2 text-sm text-gray-400 mb-6">
                <Clock className="w-4 h-4" />
                <span>{item.estimatedHours} hours estimated</span>
              </div>

              <div className="flex-1 space-y-3 mb-6">
                <p className="text-sm font-medium text-gray-300">Topics to cover:</p>
                <ul className="space-y-2">
                  {item.topics.map((topic, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-400">
                      <div className="w-1.5 h-1.5 rounded-full bg-primary mt-1.5" />
                      {topic}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="mt-auto pt-4 border-t border-white/10 flex items-center justify-between">
                <span className="text-sm font-medium text-gray-300">Status</span>
                {item.status === 'completed' ? (
                  <CheckCircle2 className="w-6 h-6 text-emerald-400" />
                ) : (
                  <Circle className="w-6 h-6 text-gray-500" />
                )}
              </div>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
};
