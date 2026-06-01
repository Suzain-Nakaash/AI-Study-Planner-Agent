import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Progress } from '../components/ui/progress';
import { Badge } from '../components/ui/badge';
import { Plus, BookOpen, Clock, Calendar } from 'lucide-react';
import { studyPlansAPI } from '../api/studyPlans';

export default function StudyPlans() {
  const { data: plans, isLoading } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
    initialData: [
      {
        id: '1',
        title: 'AWS Certified Solutions Architect',
        examName: 'AWS SAA-C03',
        examDate: '2026-08-15',
        progress: 65,
        subjects: ['Compute', 'Networking', 'Storage', 'Database'],
        estimatedHours: 120,
        createdAt: '2026-05-01',
      },
      {
        id: '2',
        title: 'React Advanced Patterns',
        examName: 'Frontend Mastery',
        examDate: '2026-07-01',
        progress: 30,
        subjects: ['Hooks', 'Context', 'Performance'],
        estimatedHours: 40,
        createdAt: '2026-05-15',
      }
    ],
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row justify-between md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Study Plans</h2>
          <p className="text-muted-foreground">Manage and track your active study plans.</p>
        </div>
        <Link to="/study-plans/new">
          <Button>
            <Plus className="mr-2 h-4 w-4" />
            Generate New Plan
          </Button>
        </Link>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {plans.map((plan) => (
          <Card key={plan.id} className="flex flex-col hover:shadow-lg transition-shadow bg-card">
            <CardHeader>
              <div className="flex justify-between items-start">
                <CardTitle className="text-xl line-clamp-2">{plan.title}</CardTitle>
                <Badge variant={plan.progress >= 50 ? 'default' : 'secondary'}>
                  {plan.progress}%
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="flex-1 space-y-4">
              <div className="space-y-2 text-sm text-muted-foreground">
                <div className="flex items-center gap-2">
                  <Calendar className="h-4 w-4" />
                  <span>Exam: {plan.examDate}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Clock className="h-4 w-4" />
                  <span>{plan.estimatedHours}h estimated</span>
                </div>
                <div className="flex items-center gap-2">
                  <BookOpen className="h-4 w-4" />
                  <span>{plan.subjects.length} Subjects</span>
                </div>
              </div>
              
              <div className="space-y-1">
                <div className="flex justify-between text-xs mb-1">
                  <span>Progress</span>
                  <span>{plan.progress}%</span>
                </div>
                <Progress value={plan.progress} className="h-2" />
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
            <CardFooter className="pt-4 border-t border-border mt-auto">
              <Button variant="outline" className="w-full">View Details</Button>
            </CardFooter>
          </Card>
        ))}
      </div>
    </div>
  );
}
