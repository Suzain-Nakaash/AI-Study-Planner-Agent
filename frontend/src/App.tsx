
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { MainLayout } from './components/layout/MainLayout';
import { Dashboard } from './pages/Dashboard';
import { StudyPlanner } from './pages/StudyPlanner';
import { StudyPlanView } from './pages/StudyPlanView';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="planner" element={<StudyPlanner />} />
          <Route path="plan" element={<StudyPlanView />} />
          <Route path="progress" element={<div className="p-8"><h1 className="text-2xl text-white">Progress Tracker (Coming Soon)</h1></div>} />
          <Route path="insights" element={<div className="p-8"><h1 className="text-2xl text-white">AI Insights (Coming Soon)</h1></div>} />
          <Route path="settings" element={<div className="p-8"><h1 className="text-2xl text-white">Settings (Coming Soon)</h1></div>} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
