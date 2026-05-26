import { useState } from 'react';
import { Card } from '../components/ui/Card';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { CalendarDays, Clock, BrainCircuit, X, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

export const StudyPlanner = () => {
  const navigate = useNavigate();
  const [examName, setExamName] = useState('');
  const [subjects, setSubjects] = useState<string[]>(['Physics', 'Chemistry']);
  const [subjectInput, setSubjectInput] = useState('');
  const [hoursPerDay, setHoursPerDay] = useState('5');
  const [studyIntensity, setStudyIntensity] = useState('medium');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAddSubject = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && subjectInput.trim()) {
      e.preventDefault();
      if (!subjects.includes(subjectInput.trim())) {
        setSubjects([...subjects, subjectInput.trim()]);
      }
      setSubjectInput('');
    }
  };

  const handleRemoveSubject = (subjectToRemove: string) => {
    setSubjects(subjects.filter(s => s !== subjectToRemove));
  };

  const handleGenerate = async () => {
    setError(null);
    
    // Frontend validation
    if (!examName.trim()) {
      setError("Exam Name is required.");
      return;
    }
    if (subjects.length === 0) {
      setError("Please add at least one subject.");
      return;
    }
    const hours = parseFloat(hoursPerDay);
    if (isNaN(hours) || hours <= 0 || hours > 24) {
      setError("Please enter a valid number of hours per day.");
      return;
    }

    if (!["low", "medium", "high"].includes(studyIntensity)) {
      alert("Invalid study intensity");
      setError("Invalid study intensity");
      return;
    }

    setIsLoading(true);
    
    const requestPayload = {
      exam_name: examName.trim(),
      subjects: subjects,
      hours_per_day: Number(hours),
      study_intensity: studyIntensity,
    };
    
    console.log("Payload:", requestPayload);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/plans/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestPayload),
      });

      const data = await response.json();
      console.log("📦 Backend response:", data);

      if (!response.ok) {
        if (response.status === 422) {
          console.error("❌ Validation error from backend:", data.detail);
          setError("Validation Error: " + JSON.stringify(data.detail));
        } else {
          setError(data.detail || "An error occurred while generating the plan.");
        }
        setIsLoading(false);
        return;
      }

      // Success!
      setIsLoading(false);
      navigate('/plan'); // Typically you would pass 'data' to the next route or store it
    } catch (err) {
      console.error("❌ Fetch error:", err);
      setError("Network error. Ensure the backend is running at http://127.0.0.1:8000");
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Create Study Plan</h1>
        <p className="text-gray-400">Configure your parameters and let AI generate the optimal schedule.</p>
      </div>

      <Card>
        <div className="space-y-6">
          {/* Error Alert */}
          {error && (
            <motion.div 
              initial={{ opacity: 0, y: -10 }} 
              animate={{ opacity: 1, y: 0 }}
              className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-xl flex items-start gap-3"
            >
              <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
              <div className="text-sm font-medium">{error}</div>
            </motion.div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Exam Name</label>
            <div className="relative">
              <CalendarDays className="absolute left-4 top-3.5 w-5 h-5 text-gray-500" />
              <Input 
                value={examName}
                onChange={(e) => setExamName(e.target.value)}
                placeholder="e.g. NEET 2026" 
                className="pl-12" 
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Subjects</label>
            <div className="p-4 bg-surface/50 border border-white/10 rounded-xl space-y-3">
              <div className="flex flex-wrap gap-2">
                {subjects.map((subject) => (
                  <Badge key={subject} variant="info" className="flex items-center gap-1.5 px-3 py-1.5 text-sm">
                    {subject}
                    <button onClick={() => handleRemoveSubject(subject)} className="hover:text-white transition-colors">
                      <X className="w-3 h-3" />
                    </button>
                  </Badge>
                ))}
              </div>
              <Input 
                value={subjectInput}
                onChange={(e) => setSubjectInput(e.target.value)}
                onKeyDown={handleAddSubject}
                placeholder="Type a subject and press Enter" 
                className="bg-transparent border-white/5"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Hours Available Per Day</label>
              <div className="relative">
                <Clock className="absolute left-4 top-3.5 w-5 h-5 text-gray-500" />
                <Input 
                  type="number" 
                  value={hoursPerDay}
                  onChange={(e) => setHoursPerDay(e.target.value)}
                  placeholder="5" 
                  min="0.5" 
                  max="16" 
                  step="0.5"
                  className="pl-12" 
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">Study Intensity</label>
              <Select 
                value={studyIntensity} 
                onChange={(e) => setStudyIntensity(e.target.value)}
              >
                <option value="low">Light</option>
                <option value="medium">Moderate</option>
                <option value="high">Intensive</option>
              </Select>
            </div>
          </div>

          <div className="pt-4">
            <Button onClick={handleGenerate} disabled={isLoading} className="w-full py-4 text-lg">
              {isLoading ? (
                <motion.div 
                  animate={{ rotate: 360 }} 
                  transition={{ repeat: Infinity, duration: 1, ease: "linear" }}
                >
                  <BrainCircuit className="w-6 h-6" />
                </motion.div>
              ) : (
                <>
                  <BrainCircuit className="w-6 h-6" /> Generate AI Plan
                </>
              )}
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
};
