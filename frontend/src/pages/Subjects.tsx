import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import { Book, Loader2 } from 'lucide-react';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';
import { Link } from 'react-router-dom';

export default function Subjects() {
  const { data, isLoading } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });

  const plans: StudyPlanBackend[] = data?.plans || [];

  // Derive subjects from all study plans and their syllabi
  const subjectMap: Record<string, { topics: string[]; planName: string; intensity: string }> = {};
  for (const plan of plans) {
    if (plan.syllabus) {
      for (const [subject, topics] of Object.entries(plan.syllabus)) {
        if (!subjectMap[subject]) {
          subjectMap[subject] = { topics: [], planName: plan.exam_name, intensity: plan.study_intensity };
        }
        subjectMap[subject].topics.push(...(Array.isArray(topics) ? topics : []));
      }
    } else {
      for (const subject of plan.subjects) {
        if (!subjectMap[subject]) {
          subjectMap[subject] = { topics: [], planName: plan.exam_name, intensity: plan.study_intensity };
        }
      }
    }
  }

  const subjects = Object.entries(subjectMap).map(([name, data]) => ({
    name,
    topicCount: data.topics.length,
    planName: data.planName,
    intensity: data.intensity,
  }));

  const getIntensityColor = (intensity: string) => {
    switch (intensity) {
      case 'high': return 'destructive';
      case 'medium': return 'secondary';
      default: return 'outline';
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
          <h2 className="text-3xl font-bold tracking-tight">Subjects</h2>
          <p className="text-muted-foreground">
            {subjects.length > 0
              ? `${subjects.length} subject${subjects.length > 1 ? 's' : ''} across your study plans.`
              : 'No subjects yet. Generate a study plan to see subjects here.'}
          </p>
        </div>
        <Link to="/study-plans/new">
          <Button>
            Generate Plan with Subjects
          </Button>
        </Link>
      </div>

      {subjects.length === 0 ? (
        <Card className="bg-card">
          <CardContent className="flex flex-col items-center justify-center py-16 text-center">
            <Book className="h-12 w-12 text-muted-foreground mb-4" />
            <h3 className="text-lg font-semibold mb-2">No subjects yet</h3>
            <p className="text-muted-foreground mb-4">Generate a study plan to populate your subjects.</p>
            <Link to="/study-plans/new">
              <Button>Generate Study Plan</Button>
            </Link>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {subjects.map((subject) => (
            <Card key={subject.name} className="bg-card">
              <CardHeader className="flex flex-row items-start justify-between space-y-0 pb-2">
                <CardTitle className="text-xl font-bold flex items-center gap-2">
                  <Book className="h-5 w-5 text-primary" />
                  {subject.name}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 pt-4">
                <div className="flex flex-wrap gap-2">
                  <Badge variant={getIntensityColor(subject.intensity) as any}>
                    {subject.intensity} intensity
                  </Badge>
                  <Badge variant="outline">{subject.topicCount} topics</Badge>
                </div>
                <div className="text-sm text-muted-foreground">
                  From: {subject.planName}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
