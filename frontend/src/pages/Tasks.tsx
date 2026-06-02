import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Checkbox } from '../components/ui/checkbox';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { ListTodo, KanbanSquare, BookOpen, Loader2 } from 'lucide-react';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';
import { analyticsAPI, ProgressUpdatePayload } from '../api/analytics';
import { toast } from 'sonner';
import { Link } from 'react-router-dom';

interface ScheduleTask {
  id: string;
  subject: string;
  topic: string;
  day: number;
  hours: number;
  priority: string;
  planId: number;
  planName: string;
  completed: boolean;
}

export default function Tasks() {
  const [, setView] = useState('list');
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });

  const plans: StudyPlanBackend[] = data?.plans || [];

  // Derive tasks from all plan schedules
  const tasks: ScheduleTask[] = [];
  for (const plan of plans) {
    if (plan.schedule && Array.isArray(plan.schedule)) {
      plan.schedule.forEach((item: any, idx: number) => {
        tasks.push({
          id: `${plan.id}-${idx}`,
          subject: item.subject || 'General',
          topic: item.topic || item.title || `Day ${item.day || idx + 1}`,
          day: item.day || idx + 1,
          hours: item.hours || 1,
          priority: item.priority || plan.study_intensity,
          planId: plan.id,
          planName: plan.exam_name,
          completed: false, // Would be tracked by progress logs
        });
      });
    }
  }

  // Log progress mutation
  const progressMutation = useMutation({
    mutationFn: (payload: ProgressUpdatePayload) => analyticsAPI.updateProgress(payload),
    onSuccess: (_, vars) => {
      queryClient.invalidateQueries({ queryKey: ['studyPlans'] });
      toast.success(`Progress logged for "${vars.topic}" ✅`);
    },
    onError: () => {
      toast.error('Failed to log progress');
    },
  });

  const handleComplete = (task: ScheduleTask) => {
    progressMutation.mutate({
      plan_id: task.planId,
      subject: task.subject,
      topic: task.topic,
      completed: true,
      time_spent_minutes: Math.round(task.hours * 60),
    });
  };

  const getPriorityColor = (priority: string) => {
    switch(priority) {
      case 'high': return 'bg-destructive/10 text-destructive border-destructive/20';
      case 'medium': return 'bg-yellow-500/10 text-yellow-600 border-yellow-500/20';
      default: return 'bg-primary/10 text-primary border-primary/20';
    }
  };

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
          <h2 className="text-3xl font-bold tracking-tight">Tasks</h2>
          <p className="text-muted-foreground">
            {tasks.length > 0
              ? `${tasks.length} scheduled tasks across ${plans.length} plan${plans.length > 1 ? 's' : ''}.`
              : 'No tasks yet. Generate a study plan to see your schedule here.'}
          </p>
        </div>
      </div>

      {tasks.length === 0 ? (
        <Card className="bg-card">
          <CardContent className="flex flex-col items-center justify-center py-16 text-center">
            <BookOpen className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">No tasks yet</h3>
            <p className="text-muted-foreground mb-4">Generate a study plan to see scheduled tasks here.</p>
            <Link to="/study-plans/new">
              <Button>Generate Study Plan</Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <Tabs defaultValue="list" className="w-full" onValueChange={setView}>
          <div className="flex justify-between items-center mb-4">
            <TabsList>
              <TabsTrigger value="list" className="flex items-center gap-2">
                <ListTodo className="h-4 w-4" /> List
              </TabsTrigger>
              <TabsTrigger value="kanban" className="flex items-center gap-2">
                <KanbanSquare className="h-4 w-4" /> Board
              </TabsTrigger>
            </TabsList>
          </div>

          <TabsContent value="list" className="m-0 space-y-4">
            {/* Group by plan */}
            {plans.filter(p => p.schedule && p.schedule.length > 0).map(plan => {
              const planTasks = tasks.filter(t => t.planId === plan.id);
              return (
                <div key={plan.id} className="space-y-2">
                  <h3 className="text-lg font-medium flex items-center gap-2">
                    {plan.exam_name}
                    <Badge variant="secondary" className="rounded-full">{planTasks.length} tasks</Badge>
                  </h3>
                  {planTasks.slice(0, 10).map(task => (
                    <Card key={task.id} className="bg-card">
                      <CardContent className="p-4 flex items-center justify-between gap-4">
                        <div className="flex items-center gap-3">
                          <Checkbox
                            checked={task.completed}
                            onCheckedChange={() => handleComplete(task)}
                            disabled={progressMutation.isPending}
                          />
                          <div>
                            <div className="font-medium">{task.topic}</div>
                            <div className="text-xs text-muted-foreground">{task.subject} • Day {task.day} • {task.hours}h</div>
                          </div>
                        </div>
                        <Badge variant="outline" className={`capitalize ${getPriorityColor(task.priority)}`}>
                          {task.priority}
                        </Badge>
                      </CardContent>
                    </Card>
                  ))}
                  {planTasks.length > 10 && (
                    <p className="text-sm text-muted-foreground px-4">
                      + {planTasks.length - 10} more tasks
                    </p>
                  )}
                </div>
              );
            })}
          </TabsContent>

          <TabsContent value="kanban" className="m-0">
            <div className="grid md:grid-cols-3 gap-6">
              {['high', 'medium', 'low'].map(priority => {
                const priorityTasks = tasks.filter(t => t.priority === priority);
                return (
                  <div key={priority} className="bg-muted/50 p-4 rounded-lg min-h-[400px]">
                    <div className="font-medium mb-4 capitalize flex justify-between items-center">
                      {priority} priority
                      <Badge variant="secondary">{priorityTasks.length}</Badge>
                    </div>
                    <div className="space-y-3">
                      {priorityTasks.slice(0, 8).map(task => (
                        <Card key={task.id} className="hover:border-primary/50 transition-colors">
                          <CardContent className="p-4 space-y-2">
                            <div className="font-medium text-sm leading-tight">{task.topic}</div>
                            <div className="flex justify-between items-center">
                              <span className="text-xs text-muted-foreground">{task.subject}</span>
                              <span className="text-xs text-muted-foreground">Day {task.day}</span>
                            </div>
                          </CardContent>
                        </Card>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </TabsContent>
        </Tabs>
      )}
    </div>
  );
}
