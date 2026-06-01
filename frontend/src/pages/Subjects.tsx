import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import { Plus, Book, MoreVertical } from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '../components/ui/dropdown-menu';

const mockSubjects = [
  { id: '1', name: 'Networking Concepts', difficulty: 'advanced', progress: 75, weeklyHours: 6, priority: 'high' },
  { id: '2', name: 'React Context API', difficulty: 'intermediate', progress: 40, weeklyHours: 4, priority: 'medium' },
  { id: '3', name: 'SQL Basics', difficulty: 'beginner', progress: 90, weeklyHours: 2, priority: 'low' },
];

export default function Subjects() {
  const getDifficultyColor = (diff: string) => {
    switch(diff) {
      case 'advanced': return 'destructive';
      case 'intermediate': return 'warning';
      default: return 'success';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row justify-between md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Subjects</h2>
          <p className="text-muted-foreground">Manage your study topics and curriculum.</p>
        </div>
        <Button>
          <Plus className="mr-2 h-4 w-4" />
          Add Subject
        </Button>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {mockSubjects.map(subject => (
          <Card key={subject.id} className="bg-card">
            <CardHeader className="flex flex-row items-start justify-between space-y-0 pb-2">
              <CardTitle className="text-xl font-bold flex items-center gap-2">
                <Book className="h-5 w-5 text-primary" />
                {subject.name}
              </CardTitle>
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" className="h-8 w-8 p-0">
                    <span className="sr-only">Open menu</span>
                    <MoreVertical className="h-4 w-4" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuItem>Edit</DropdownMenuItem>
                  <DropdownMenuItem className="text-destructive">Delete</DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </CardHeader>
            <CardContent className="space-y-4 pt-4">
              <div className="flex flex-wrap gap-2">
                <Badge variant="outline" className={`border-${getDifficultyColor(subject.difficulty)} text-${getDifficultyColor(subject.difficulty)}`}>
                  {subject.difficulty}
                </Badge>
                <Badge variant="secondary">Priority: {subject.priority}</Badge>
                <Badge variant="outline">{subject.weeklyHours}h / week</Badge>
              </div>
              <div className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span>Mastery Level</span>
                  <span>{subject.progress}%</span>
                </div>
                <Progress value={subject.progress} className="h-2" />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
