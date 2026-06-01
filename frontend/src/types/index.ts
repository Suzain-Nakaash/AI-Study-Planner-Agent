export interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
}

export interface StudyPlan {
  id: string;
  title: string;
  examName: string;
  examDate: string;
  progress: number;
  subjects: string[];
  estimatedHours: number;
  createdAt: string;
}

export interface Task {
  id: string;
  title: string;
  description?: string;
  status: 'pending' | 'in-progress' | 'completed';
  dueDate: string;
  studyPlanId: string;
  subjectId?: string;
  priority: 'low' | 'medium' | 'high';
}

export interface Subject {
  id: string;
  name: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  priority: 'low' | 'medium' | 'high';
  weeklyHours: number;
  progress: number;
}

export interface DashboardStats {
  totalHours: number;
  tasksCompleted: number;
  activeSubjects: number;
  upcomingExams: number;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface Analytics {
  totalHours: number;
  averageDailyHours: number;
  completionRate: number;
  streak: number;
}
