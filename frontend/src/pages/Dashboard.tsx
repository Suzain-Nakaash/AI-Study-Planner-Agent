import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Clock, CheckCircle2, BookOpen, GraduationCap, Loader2 } from 'lucide-react';
import {

  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
} from 'recharts';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';

export default function Dashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });

  const plans: StudyPlanBackend[] = data?.plans || [];

  // Compute dashboard stats from real plan data
  const totalTopics = plans.reduce((sum, p) => sum + p.total_topics, 0);
  const completedTopics = plans.reduce((sum, p) => sum + p.completed_count, 0);
  const totalSubjects = new Set(plans.flatMap(p => p.subjects)).size;
  const totalHours = plans.reduce((sum, p) => sum + p.hours_per_day, 0);

  // Build chart data from subjects across all plans
  const subjectProgress: Record<string, { total: number; completed: number }> = {};
  for (const plan of plans) {
    const topicsPerSubject: [string, string[]][] = plan.syllabus
      ? Object.entries(plan.syllabus)
      : plan.subjects.map(s => [s, []]);
    
    for (const [subject, topics] of topicsPerSubject) {
      if (!subjectProgress[subject]) {
        subjectProgress[subject] = { total: 0, completed: 0 };
      }
      const count = Array.isArray(topics) ? topics.length : 0;
      subjectProgress[subject].total += count;
    }
  }

  const subjectChartData = Object.entries(subjectProgress).map(([name, data]) => ({
    name: name.length > 12 ? name.slice(0, 12) + '…' : name,
    completed: data.total > 0 ? Math.round((data.completed / data.total) * 100) : 0,
    topics: data.total,
  }));

  // Plan progress for line chart
  const planChartData = plans.map((plan) => ({
    name: plan.exam_name.length > 15 ? plan.exam_name.slice(0, 15) + '…' : plan.exam_name,
    progress: plan.progress_percentage,
  }));

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row justify-between md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Dashboard</h2>
          <p className="text-muted-foreground">
            {plans.length > 0
              ? `Welcome back! You have ${plans.length} active plan${plans.length > 1 ? 's' : ''}.`
              : 'Welcome! Generate your first study plan to get started.'}
          </p>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="bg-card">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Study Plans</CardTitle>
            <GraduationCap className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{plans.length}</div>
            <p className="text-xs text-muted-foreground">Active study plans</p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Topics Completed</CardTitle>
            <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{completedTopics} / {totalTopics}</div>
            <p className="text-xs text-muted-foreground">
              {totalTopics > 0 ? Math.round((completedTopics / totalTopics) * 100) : 0}% overall progress
            </p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Active Subjects</CardTitle>
            <BookOpen className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalSubjects}</div>
            <p className="text-xs text-muted-foreground">Across all plans</p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">Daily Hours</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalHours}h</div>
            <p className="text-xs text-muted-foreground">Total allocated daily</p>
          </CardContent>
        </Card>
      </div>

      {plans.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
          <Card className="col-span-4 bg-card">
            <CardHeader>
              <CardTitle>Plan Progress</CardTitle>
            </CardHeader>
            <CardContent className="pl-2">
              <div className="h-[300px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={planChartData}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                    <XAxis 
                      dataKey="name" 
                      stroke="hsl(var(--muted-foreground))"
                      fontSize={12}
                      tickLine={false}
                      axisLine={false}
                    />
                    <YAxis
                      stroke="hsl(var(--muted-foreground))"
                      fontSize={12}
                      tickLine={false}
                      axisLine={false}
                      tickFormatter={(value) => `${value}%`}
                      domain={[0, 100]}
                    />
                    <Tooltip 
                      contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }}
                    />
                    <Bar dataKey="progress" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} barSize={40} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          <Card className="col-span-3 bg-card">
            <CardHeader>
              <CardTitle>Subject Coverage</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[300px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={subjectChartData} layout="vertical" margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} stroke="hsl(var(--border))" />
                    <XAxis type="number" hide />
                    <YAxis 
                      dataKey="name" 
                      type="category" 
                      axisLine={false} 
                      tickLine={false} 
                      fontSize={12}
                      stroke="hsl(var(--muted-foreground))"
                      width={80}
                    />
                    <Tooltip
                      cursor={{ fill: 'hsl(var(--muted))' }}
                      contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }}
                    />
                    <Bar dataKey="topics" fill="hsl(var(--primary))" radius={[0, 4, 4, 0]} barSize={24} name="Topics" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
