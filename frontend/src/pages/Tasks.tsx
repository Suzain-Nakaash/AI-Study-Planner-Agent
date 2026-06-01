import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Checkbox } from '../components/ui/checkbox';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Plus, Filter, Calendar, ListTodo, KanbanSquare } from 'lucide-react';

const mockTasks = [
  { id: '1', title: 'Review AWS VPC architecture', status: 'pending', priority: 'high', dueDate: 'Today' },
  { id: '2', title: 'Complete Math Quiz 4', status: 'in-progress', priority: 'medium', dueDate: 'Tomorrow' },
  { id: '3', title: 'Read Chapter 5 - History', status: 'completed', priority: 'low', dueDate: 'Yesterday' },
  { id: '4', title: 'Practice React hooks exercises', status: 'pending', priority: 'high', dueDate: 'Today' },
];

export default function Tasks() {
  const [view, setView] = useState('list');

  const getPriorityColor = (priority: string) => {
    switch(priority) {
      case 'high': return 'bg-destructive/10 text-destructive border-destructive/20';
      case 'medium': return 'bg-warning/10 text-warning border-warning/20';
      default: return 'bg-primary/10 text-primary border-primary/20';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row justify-between md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-bold tracking-tight">Tasks</h2>
          <p className="text-muted-foreground">Manage your daily study goals and assignments.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="icon">
            <Filter className="h-4 w-4" />
          </Button>
          <Button>
            <Plus className="mr-2 h-4 w-4" />
            Add Task
          </Button>
        </div>
      </div>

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
          {['pending', 'in-progress', 'completed'].map(statusGroup => {
            const tasks = mockTasks.filter(t => t.status === statusGroup);
            if (tasks.length === 0) return null;
            
            return (
              <div key={statusGroup} className="space-y-2">
                <h3 className="text-lg font-medium capitalize flex items-center gap-2">
                  {statusGroup.replace('-', ' ')}
                  <Badge variant="secondary" className="rounded-full">{tasks.length}</Badge>
                </h3>
                {tasks.map(task => (
                  <Card key={task.id} className={`bg-card ${task.status === 'completed' ? 'opacity-60' : ''}`}>
                    <CardContent className="p-4 flex items-center justify-between gap-4">
                      <div className="flex items-center gap-3">
                        <Checkbox checked={task.status === 'completed'} />
                        <div className={`font-medium ${task.status === 'completed' ? 'line-through text-muted-foreground' : ''}`}>
                          {task.title}
                        </div>
                      </div>
                      <div className="flex items-center gap-3">
                        <Badge variant="outline" className="flex items-center gap-1 text-xs">
                          <Calendar className="h-3 w-3" />
                          {task.dueDate}
                        </Badge>
                        <Badge variant="outline" className={`capitalize ${getPriorityColor(task.priority)}`}>
                          {task.priority}
                        </Badge>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            );
          })}
        </TabsContent>

        <TabsContent value="kanban" className="m-0">
          <div className="grid md:grid-cols-3 gap-6">
            {['pending', 'in-progress', 'completed'].map(column => (
              <div key={column} className="bg-muted/50 p-4 rounded-lg min-h-[500px]">
                <div className="font-medium mb-4 capitalize flex justify-between items-center">
                  {column.replace('-', ' ')}
                  <Badge variant="secondary">{mockTasks.filter(t => t.status === column).length}</Badge>
                </div>
                <div className="space-y-3">
                  {mockTasks.filter(t => t.status === column).map(task => (
                    <Card key={task.id} className="cursor-grab active:cursor-grabbing hover:border-primary/50 transition-colors">
                      <CardContent className="p-4 space-y-3">
                        <div className="font-medium text-sm leading-tight">{task.title}</div>
                        <div className="flex justify-between items-center">
                          <Badge variant="outline" className={`text-[10px] uppercase ${getPriorityColor(task.priority)}`}>
                            {task.priority}
                          </Badge>
                          <span className="text-xs text-muted-foreground">{task.dueDate}</span>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
