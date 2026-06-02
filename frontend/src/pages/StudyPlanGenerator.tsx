import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Loader2, Sparkles } from 'lucide-react';
import { studyPlansAPI, GeneratePlanPayload } from '../api/studyPlans';
import { useNavigate } from 'react-router-dom';
import { toast } from 'sonner';

export default function StudyPlanGenerator() {
  const [isGenerating, setIsGenerating] = useState(false);
  const [examName, setExamName] = useState('');
  const [subjects, setSubjects] = useState('');
  const [hoursPerDay, setHoursPerDay] = useState('');
  const [intensity, setIntensity] = useState<'low' | 'medium' | 'high'>('medium');
  const navigate = useNavigate();

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsGenerating(true);
    
    try {
      // Parse subjects from comma-separated input
      const subjectList = subjects
        .split(',')
        .map(s => s.trim())
        .filter(s => s.length > 0);

      if (subjectList.length === 0) {
        toast.error('Please enter at least one subject');
        setIsGenerating(false);
        return;
      }

      // Build the payload matching the backend's StudyPlanRequest schema
      const payload: GeneratePlanPayload = {
        exam_name: examName,
        subjects: subjectList,
        hours_per_day: parseFloat(hoursPerDay),
        study_intensity: intensity,
      };

      const newPlan = await studyPlansAPI.generate(payload);
      toast.success(`Study plan generated! ${newPlan.total_topics} topics across ${newPlan.subjects.length} subjects.`);
      navigate('/study-plans');
    } catch (error: unknown) {
      const err = error as { response?: { data?: { detail?: string } } };
      const detail = err?.response?.data?.detail;
      toast.error(typeof detail === 'string' ? detail : 'Failed to generate study plan. Check your API key.');
      console.error('Generate error:', err?.response?.data || error);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Generate AI Study Plan</h2>
        <p className="text-muted-foreground">Let AI create a personalized schedule optimized for your success.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Exam Details &amp; Preferences</CardTitle>
          <CardDescription>Fill out the form below so we can tailor the plan to your needs.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleGenerate} className="space-y-6">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="examName">Target Exam / Goal</Label>
                <Input
                  id="examName"
                  placeholder="e.g. AWS Solutions Architect"
                  value={examName}
                  onChange={(e) => setExamName(e.target.value)}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="dailyHours">Available Daily Study Hours</Label>
                <Input
                  id="dailyHours"
                  type="number"
                  min="0.5"
                  max="16"
                  step="0.5"
                  placeholder="e.g. 4"
                  value={hoursPerDay}
                  onChange={(e) => setHoursPerDay(e.target.value)}
                  required
                />
              </div>
            </div>
            
            <div className="space-y-2">
              <Label>Subjects to Cover (comma separated)</Label>
              <Input
                placeholder="e.g. Networking, Security, Compute, Database"
                value={subjects}
                onChange={(e) => setSubjects(e.target.value)}
                required
              />
            </div>

            <div className="space-y-2">
              <Label>Study Intensity</Label>
              <div className="grid grid-cols-3 gap-3">
                {(['low', 'medium', 'high'] as const).map((level) => (
                  <Button
                    key={level}
                    type="button"
                    variant={intensity === level ? 'default' : 'outline'}
                    className="capitalize"
                    onClick={() => setIntensity(level)}
                  >
                    {level === 'low' && '🌱 '}
                    {level === 'medium' && '⚡ '}
                    {level === 'high' && '🔥 '}
                    {level}
                  </Button>
                ))}
              </div>
            </div>

            <Button type="submit" className="w-full" disabled={isGenerating}>
              {isGenerating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Generating Plan (this takes ~20s)...
                </>
              ) : (
                <>
                  <Sparkles className="mr-2 h-4 w-4" />
                  Generate AI Study Plan
                </>
              )}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
