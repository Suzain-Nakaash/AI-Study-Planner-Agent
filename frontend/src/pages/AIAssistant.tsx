import { useState, useRef, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Avatar, AvatarFallback } from '../components/ui/avatar';
import { Send, Bot, User, Sparkles, Loader2 } from 'lucide-react';
import { useAuthStore } from '../store/useAuthStore';
import { studyPlansAPI, StudyPlanBackend } from '../api/studyPlans';
import { aiAPI } from '../api/ai';
import { ChatMessage } from '../types';
import { toast } from 'sonner';

export default function AIAssistant() {
  const { user } = useAuthStore();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      role: 'assistant',
      content: "Hello! I'm your AI Study Assistant. I can analyze your study plans and give you insights. Try asking:\n\n• \"Analyze my progress\"\n• \"What are my weak subjects?\"\n• \"Give me study tips\"",
      timestamp: new Date().toISOString(),
    }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Fetch plans for context
  const { data } = useQuery({
    queryKey: ['studyPlans'],
    queryFn: studyPlansAPI.getAll,
  });
  const plans: StudyPlanBackend[] = data?.plans || [];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMsg]);
    const question = input;
    setInput('');
    setIsTyping(true);

    try {
      if (plans.length === 0) {
        // No plans to analyze
        const aiMsg: ChatMessage = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: "You don't have any study plans yet! Go to **Study Plans → Generate New Plan** to create one, then I can analyze your progress and give personalized insights.",
          timestamp: new Date().toISOString(),
        };
        setMessages(prev => [...prev, aiMsg]);
      } else {
        // Generate real AI insights for the first plan
        const planId = plans[0].id;
        const insights = await aiAPI.generateInsights(planId);
        
        // Build a rich response from the AI insights
        const parts: string[] = [];
        
        if (insights.content) {
          parts.push(`📊 **Analysis for "${plans[0].exam_name}":**\n${insights.content}`);
        }
        
        if (insights.weak_subjects && insights.weak_subjects.length > 0) {
          parts.push(`\n⚠️ **Weak Subjects:** ${insights.weak_subjects.join(', ')}`);
        }

        if (insights.recommendations && insights.recommendations.length > 0) {
          parts.push(`\n💡 **Recommendations:**\n${insights.recommendations.map(r => `• ${r}`).join('\n')}`);
        }

        if (insights.study_tips && insights.study_tips.length > 0) {
          parts.push(`\n📝 **Study Tips:**\n${insights.study_tips.map(t => `• ${t}`).join('\n')}`);
        }

        if (insights.progress_snapshot !== null && insights.progress_snapshot !== undefined) {
          parts.push(`\n📈 **Current Progress:** ${insights.progress_snapshot}%`);
        }

        const aiMsg: ChatMessage = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: parts.join('\n') || "I analyzed your plan but couldn't generate detailed insights. Try again in a moment.",
          timestamp: new Date().toISOString(),
        };
        setMessages(prev => [...prev, aiMsg]);
      }
    } catch (err: any) {
      const aiMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: "Sorry, I couldn't generate insights right now. Make sure the backend is running and your OpenAI API key is configured.",
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => [...prev, aiMsg]);
      toast.error('Failed to generate AI insights');
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] space-y-4">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">AI Assistant</h2>
        <p className="text-muted-foreground">
          Get AI-powered insights on your study plans.
          {plans.length > 0 && ` Analyzing ${plans.length} plan${plans.length > 1 ? 's' : ''}.`}
        </p>
      </div>

      <div className="flex-1 flex gap-4 overflow-hidden">
        {/* Sidebar — Plan Selection */}
        <Card className="hidden md:flex w-64 bg-card flex-col">
          <div className="p-4 border-b border-border font-medium flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-primary" />
            Your Plans
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-2">
            {plans.length === 0 ? (
              <p className="text-sm text-muted-foreground p-2">No plans yet</p>
            ) : (
              plans.map(plan => (
                <Button key={plan.id} variant="ghost" className="w-full justify-start text-sm h-auto py-3">
                  {plan.exam_name}
                  <span className="ml-auto text-xs text-muted-foreground">{plan.progress_percentage}%</span>
                </Button>
              ))
            )}
          </div>
        </Card>

        {/* Main Chat Area */}
        <Card className="flex-1 flex flex-col bg-card overflow-hidden">
          <CardContent className="flex-1 overflow-y-auto p-4 space-y-6">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
              >
                <Avatar className="h-8 w-8 shrink-0 mt-1">
                  {msg.role === 'assistant' ? (
                    <div className="bg-primary h-full w-full flex items-center justify-center">
                      <Bot className="h-5 w-5 text-primary-foreground" />
                    </div>
                  ) : (
                    <AvatarFallback><User className="h-5 w-5" /></AvatarFallback>
                  )}
                </Avatar>
                <div className={`flex flex-col max-w-[80%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`rounded-2xl px-4 py-2 ${
                    msg.role === 'user' 
                      ? 'bg-primary text-primary-foreground' 
                      : 'bg-muted text-foreground'
                  }`}>
                    <p className="text-sm leading-relaxed whitespace-pre-line">{msg.content}</p>
                  </div>
                  <span className="text-xs text-muted-foreground mt-1 px-1">
                    {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </div>
            ))}
            {isTyping && (
              <div className="flex gap-4">
                <Avatar className="h-8 w-8 shrink-0">
                  <div className="bg-primary h-full w-full flex items-center justify-center">
                    <Bot className="h-5 w-5 text-primary-foreground" />
                  </div>
                </Avatar>
                <div className="bg-muted rounded-2xl px-4 py-3 flex gap-1 items-center">
                  <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                  <span className="text-sm text-muted-foreground ml-2">Analyzing your plans...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </CardContent>
          <div className="p-4 border-t border-border bg-background/50">
            <form onSubmit={handleSend} className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about your study progress..."
                className="flex-1 rounded-full px-4"
              />
              <Button type="submit" size="icon" className="rounded-full shrink-0" disabled={!input.trim() || isTyping}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </div>
        </Card>
      </div>
    </div>
  );
}
