import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Progress } from '../components/ui/progress';
import { Badge } from '../components/ui/badge';
import { Plus, BookOpen, Clock, Trash2, RefreshCw, Loader2 } from 'lucide-react';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';
import { toast } from 'sonner';

export default function StudyPlans() {
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => studyPlansAPI.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['studyPlans'] });
      toast.success('Study plan deleted');
    },
    onError: () => {
      toast.error('Failed to delete plan');
    },
  });

  const regenerateMutation = useMutation({
    mutationFn: (id: number) => studyPlansAPI.regenerate(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['studyPlans'] });
      toast.success('Schedule regenerated!');
    },
    onError: () => {
      toast.error('Failed to regenerate schedule');
    },
  });

  const plans: StudyPlanBackend[] = data?.plans || [];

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
          <h2 className="text-3xl font-bold tracking-tight">Study Plans</h2>
          <p className="text-muted-foreground">
            {plans.length > 0
              ? `You have ${plans.length} study plan${plans.length > 1 ? 's' : ''}.`
              : 'No study plans yet. Generate one to get started!'}
          </p>
        </div>
        <Link to="/study-plans/new">
          <Button>
            <Plus className="mr-2 h-4 w-4" />
            Generate New Plan
          </Button>
        </Link>
      </div>

      {error && (
        <div className="p-4 text-sm text-destructive bg-destructive/10 rounded-md">
          Failed to load study plans. Is the backend running?
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {plans.map((plan) => {
          const topicCount = plan.syllabus
            ? Object.values(plan.syllabus).reduce((sum, topics) => sum + topics.length, 0)
            : plan.total_topics;

          return (
            <Card key={plan.id} className="flex flex-col hover:shadow-lg transition-shadow bg-card">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <CardTitle className="text-xl line-clamp-2">{plan.exam_name}</CardTitle>
                  <Badge variant={plan.progress_percentage >= 50 ? 'default' : 'secondary'}>
                    {plan.progress_percentage}%
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="flex-1 space-y-4">
                <div className="space-y-2 text-sm text-muted-foreground">
                  <div className="flex items-center gap-2">
                    <Clock className="h-4 w-4" />
                    <span>{plan.hours_per_day}h/day • {plan.study_intensity} intensity</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <BookOpen className="h-4 w-4" />
                    <span>{topicCount} topics • {plan.completed_count} completed</span>
                  </div>
                </div>
                
                <div className="space-y-1">
                  <div className="flex justify-between text-xs mb-1">
                    <span>Progress</span>
                    <span>{plan.progress_percentage}%</span>
                  </div>
                  <Progress value={plan.progress_percentage} className="h-2" />
                </div>

                <div className="flex flex-wrap gap-1 mt-3">
                  {plan.subjects.slice(0, 3).map(sub => (
                    <Badge key={sub} variant="outline" className="text-xs font-normal">{sub}</Badge>
                  ))}
                  {plan.subjects.length > 3 && (
                    <Badge variant="outline" className="text-xs font-normal">+{plan.subjects.length - 3}</Badge>
                  )}
                </div>
              </CardContent>
              <CardFooter className="pt-4 border-t border-border mt-auto gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  className="flex-1"
                  onClick={() => regenerateMutation.mutate(plan.id)}
                  disabled={regenerateMutation.isPending}
                >
                  <RefreshCw className="mr-1 h-3 w-3" />
                  Regenerate
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  className="text-destructive hover:text-destructive"
                  onClick={() => {
                    if (confirm('Delete this study plan?')) {
                      deleteMutation.mutate(plan.id);
                    }
                  }}
                  disabled={deleteMutation.isPending}
                >
                  <Trash2 className="h-3 w-3" />
                </Button>
              </CardFooter>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
