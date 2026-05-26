export const userStats = {
  consistencyStreak: 12,
  weeklyGoalHours: 20,
  hoursCompleted: 14.5,
  overallProgress: 72,
};

export const subjectPerformance = [
  { subject: 'Machine Learning', score: 85 },
  { subject: 'Data Structures', score: 92 },
  { subject: 'Linear Algebra', score: 68 },
  { subject: 'Database Systems', score: 78 },
];

export const weeklyHoursData = [
  { name: 'Mon', hours: 2.5 },
  { name: 'Tue', hours: 3.0 },
  { name: 'Wed', hours: 1.5 },
  { name: 'Thu', hours: 4.0 },
  { name: 'Fri', hours: 2.0 },
  { name: 'Sat', hours: 5.5 },
  { name: 'Sun', hours: 0 },
];

export const aiInsights = [
  {
    id: 1,
    message: "Focus more on Linear Algebra.",
    type: "warning",
  },
  {
    id: 2,
    message: "Revision frequency for Database Systems is low.",
    type: "info",
  },
  {
    id: 3,
    message: "You perform best in evening sessions (6 PM - 9 PM).",
    type: "success",
  }
];

export const mockStudyPlan = [
  {
    id: '1',
    day: 'Monday',
    subject: 'Machine Learning',
    topics: ['Neural Networks', 'Backpropagation'],
    estimatedHours: 2.5,
    status: 'completed',
  },
  {
    id: '2',
    day: 'Tuesday',
    subject: 'Linear Algebra',
    topics: ['Eigenvectors', 'Eigenvalues'],
    estimatedHours: 2.0,
    status: 'in-progress',
  },
  {
    id: '3',
    day: 'Wednesday',
    subject: 'Database Systems',
    topics: ['Normalization', 'SQL Joins'],
    estimatedHours: 3.0,
    status: 'pending',
  },
  {
    id: '4',
    day: 'Thursday',
    subject: 'Data Structures',
    topics: ['Graphs', 'Dijkstra Algorithm'],
    estimatedHours: 2.5,
    status: 'pending',
  },
];
