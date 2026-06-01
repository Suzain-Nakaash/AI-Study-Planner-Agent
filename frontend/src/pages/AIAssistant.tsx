import { useState, useRef, useEffect } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { Send, Bot, User, Sparkles } from 'lucide-react';
import { useAuthStore } from '../store/useAuthStore';
import { ChatMessage } from '../types';

export default function AIAssistant() {
  const { user } = useAuthStore();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: '1',
      role: 'assistant',
      content: "Hello! I'm your AI Study Assistant. How can I help you today?",
      timestamp: new Date().toISOString(),
    }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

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
    setInput('');
    setIsTyping(true);

    // Simulate API delay
    setTimeout(() => {
      const aiMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: "I've analyzed your study schedule. You're making great progress! To improve further, I suggest dedicating 30 more minutes to Networking concepts.",
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => [...prev, aiMsg]);
      setIsTyping(false);
    }, 1500);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)] space-y-4">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">AI Assistant</h2>
        <p className="text-muted-foreground">Chat with your personalized AI tutor and planner.</p>
      </div>

      <div className="flex-1 flex gap-4 overflow-hidden">
        {/* Sidebar History (Hidden on mobile) */}
        <Card className="hidden md:flex w-64 bg-card flex-col">
          <div className="p-4 border-b border-border font-medium flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-primary" />
            Recent Chats
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-2">
            <Button variant="ghost" className="w-full justify-start text-sm h-auto py-3">
              How to optimize my schedule?
            </Button>
            <Button variant="ghost" className="w-full justify-start text-sm h-auto py-3 text-muted-foreground">
              Explain React Context
            </Button>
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
                    <>
                      <AvatarImage src={user?.avatar} />
                      <AvatarFallback><User className="h-5 w-5" /></AvatarFallback>
                    </>
                  )}
                </Avatar>
                <div className={`flex flex-col max-w-[80%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`rounded-2xl px-4 py-2 ${
                    msg.role === 'user' 
                      ? 'bg-primary text-primary-foreground' 
                      : 'bg-muted text-foreground'
                  }`}>
                    <p className="text-sm leading-relaxed">{msg.content}</p>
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
                  <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" />
                  <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce [animation-delay:0.2s]" />
                  <div className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce [animation-delay:0.4s]" />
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
                placeholder="Ask your AI tutor anything..."
                className="flex-1 rounded-full px-4"
              />
              <Button type="submit" size="icon" className="rounded-full shrink-0" disabled={!input.trim()}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </div>
        </Card>
      </div>
    </div>
  );
}
