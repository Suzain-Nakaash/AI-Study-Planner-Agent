// ===== Types matching the backend API responses =====

// User returned by GET /api/auth/me
export interface User {
  id: string | number;
  name: string;
  username?: string;
  email: string;
  avatar?: string;
  study_streak?: number;
  longest_streak?: number;
}

// Study plan from the backend
export interface StudyPlan {
  id: number;
  exam_name: string;
  subjects: string[];
  hours_per_day: number;
  study_intensity: string;
  syllabus: Record<string, string[]> | null;
  schedule: Record<string, unknown>[] | null;
  total_topics: number;
  completed_count: number;
  progress_percentage: number;
  status: string;
  created_at: string;
  updated_at: string | null;
  // Legacy compat fields (used by some UI components)
  title?: string;
  examName?: string;
  examDate?: string;
  progress?: number;
  estimatedHours?: number;
  createdAt?: string;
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
