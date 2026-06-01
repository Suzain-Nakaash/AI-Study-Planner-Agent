import { Link } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Bot, Zap, Calendar, Target, LayoutDashboard } from 'lucide-react';

export default function Landing() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="px-4 lg:px-6 h-16 flex items-center border-b border-border">
        <Link to="/" className="flex items-center justify-center">
          <div className="w-8 h-8 bg-primary rounded-md flex items-center justify-center mr-2">
            <Bot className="text-white h-5 w-5" />
          </div>
          <span className="font-bold text-xl">AI Study Planner</span>
        </Link>
        <nav className="ml-auto flex gap-4 sm:gap-6">
          <Link to="/login">
            <Button variant="ghost">Log in</Button>
          </Link>
          <Link to="/signup">
            <Button>Get Started</Button>
          </Link>
        </nav>
      </header>
      <main className="flex-1">
        <section className="w-full py-24 md:py-32 lg:py-48 xl:py-56 text-center flex flex-col items-center justify-center bg-gradient-to-b from-background to-muted/50">
          <div className="container px-4 md:px-6">
            <div className="flex flex-col items-center space-y-4">
              <div className="space-y-2">
                <h1 className="text-4xl font-bold tracking-tighter sm:text-5xl md:text-6xl lg:text-7xl">
                  Plan Smarter. <span className="text-primary">Study Better.</span> Achieve More.
                </h1>
                <p className="mx-auto max-w-[700px] text-muted-foreground md:text-xl/relaxed lg:text-base/relaxed xl:text-xl/relaxed mt-4">
                  AI-powered study planning that adapts to your goals, exams, and learning pace.
                </p>
              </div>
              <div className="flex gap-4 mt-8">
                <Link to="/signup">
                  <Button size="lg" className="h-12 px-8">Get Started</Button>
                </Link>
                <Link to="/dashboard">
                  <Button size="lg" variant="outline" className="h-12 px-8">View Demo</Button>
                </Link>
              </div>
            </div>
          </div>
        </section>
        <section className="w-full py-20 md:py-32 bg-background">
          <div className="container px-4 md:px-6 mx-auto">
            <div className="grid gap-12 sm:grid-cols-2 lg:grid-cols-4">
              <div className="flex flex-col items-center space-y-4 text-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                  <Bot className="h-8 w-8 text-primary" />
                </div>
                <h3 className="text-xl font-bold">AI Schedule Generation</h3>
                <p className="text-muted-foreground">Automatically create optimal study schedules based on your exams and availability.</p>
              </div>
              <div className="flex flex-col items-center space-y-4 text-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                  <Zap className="h-8 w-8 text-primary" />
                </div>
                <h3 className="text-xl font-bold">Smart Prioritization</h3>
                <p className="text-muted-foreground">Focus on what matters most with AI-driven task prioritization.</p>
              </div>
              <div className="flex flex-col items-center space-y-4 text-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                  <Target className="h-8 w-8 text-primary" />
                </div>
                <h3 className="text-xl font-bold">Progress Tracking</h3>
                <p className="text-muted-foreground">Monitor your performance and adjust your plan in real-time.</p>
              </div>
              <div className="flex flex-col items-center space-y-4 text-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                  <LayoutDashboard className="h-8 w-8 text-primary" />
                </div>
                <h3 className="text-xl font-bold">Analytics Dashboard</h3>
                <p className="text-muted-foreground">Gain insights into your study habits with comprehensive analytics.</p>
              </div>
            </div>
          </div>
        </section>
      </main>
      <footer className="flex flex-col gap-2 sm:flex-row py-6 w-full shrink-0 items-center px-4 md:px-6 border-t border-border">
        <p className="text-xs text-muted-foreground">© 2026 AI Study Planner. All rights reserved.</p>
        <nav className="sm:ml-auto flex gap-4 sm:gap-6">
          <Link className="text-xs hover:underline underline-offset-4" to="#">
            Terms of Service
          </Link>
          <Link className="text-xs hover:underline underline-offset-4" to="#">
            Privacy Policy
          </Link>
        </nav>
      </footer>
    </div>
  );
}
