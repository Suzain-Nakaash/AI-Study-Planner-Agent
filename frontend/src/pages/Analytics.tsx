import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Loader2 } from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  Legend
} from 'recharts';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';
import { useAuthStore } from '../store/useAuthStore';

const COLORS = ['hsl(var(--primary))', 'hsl(var(--chart-2))', 'hsl(var(--chart-3))', 'hsl(var(--chart-4))', 'hsl(var(--chart-5))'];

export default function Analytics() {
  const { user } = useAuthStore();

  const { data, isLoading } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });

  const plans: StudyPlanBackend[] = data?.plans || [];

  // Compute analytics from real data
  const totalTopics = plans.reduce((sum, p) => sum + p.total_topics, 0);
  const completedTopics = plans.reduce((sum, p) => sum + p.completed_count, 0);
  const totalHoursAllocated = plans.reduce((sum, p) => sum + p.hours_per_day, 0);
  const avgDailyHours = plans.length > 0 ? (totalHoursAllocated / plans.length).toFixed(1) : '0';
  const completionRate = totalTopics > 0 ? Math.round((completedTopics / totalTopics) * 100) : 0;

  // Subject distribution from syllabi
  const subjectTopicCounts: Record<string, number> = {};
  for (const plan of plans) {
    if (plan.syllabus) {
      for (const [subject, topics] of Object.entries(plan.syllabus)) {
        const count = Array.isArray(topics) ? topics.length : 0;
        subjectTopicCounts[subject] = (subjectTopicCounts[subject] || 0) + count;
      }
    }
  }
  const subjectPieData = Object.entries(subjectTopicCounts).map(([name, value]) => ({
    name: name.length > 15 ? name.slice(0, 15) + '…' : name,
    value,
  }));

  // Plan-by-plan progress for bar chart
  const planProgressData = plans.map(plan => ({
    name: plan.exam_name.length > 12 ? plan.exam_name.slice(0, 12) + '…' : plan.exam_name,
    progress: plan.progress_percentage,
    topics: plan.total_topics,
  }));

  // Hours per intensity chart
  const intensityCounts: Record<string, number> = {};
  for (const plan of plans) {
    intensityCounts[plan.study_intensity] = (intensityCounts[plan.study_intensity] || 0) + 1;
  }
  const intensityData = Object.entries(intensityCounts).map(([name, count]) => ({
    day: name.charAt(0).toUpperCase() + name.slice(1),
    score: count,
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
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Analytics</h2>
        <p className="text-muted-foreground">Deep dive into your study habits and performance.</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="bg-card">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Total Topics</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{totalTopics}</div>
            <p className="text-xs text-muted-foreground">{completedTopics} completed</p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Daily Hours</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{avgDailyHours}h</div>
            <p className="text-xs text-muted-foreground">Avg across plans</p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Completion Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{completionRate}%</div>
            <p className="text-xs text-muted-foreground">Overall progress</p>
          </CardContent>
        </Card>
        <Card className="bg-card">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">Study Streak</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{user?.study_streak || 0} Days</div>
            <p className="text-xs text-muted-foreground">Best: {user?.longest_streak || 0} Days</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card className="bg-card">
          <CardHeader>
            <CardTitle>Plan Progress</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              {planProgressData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={planProgressData}>
                    <defs>
                      <linearGradient id="colorProgress" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                    <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} />
                    <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} domain={[0, 100]} tickFormatter={v => `${v}%`} />
                    <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }} />
                    <Area type="monotone" dataKey="progress" stroke="hsl(var(--primary))" fillOpacity={1} fill="url(#colorProgress)" />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-full text-muted-foreground">
                  No plan data yet
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card">
          <CardHeader>
            <CardTitle>Subject Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              {subjectPieData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={subjectPieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {subjectPieData.map((_entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-full text-muted-foreground">
                  No subject data yet
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card md:col-span-2">
          <CardHeader>
            <CardTitle>Plans by Intensity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              {intensityData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={intensityData}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--border))" />
                    <XAxis dataKey="day" stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} />
                    <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} />
                    <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }} cursor={{ fill: 'hsl(var(--muted))' }} />
                    <Bar dataKey="score" fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} name="Plans" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-full text-muted-foreground">
                  No data yet
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
