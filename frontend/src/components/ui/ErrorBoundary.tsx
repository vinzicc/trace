import { Component, type ErrorInfo, type ReactNode } from "react";
import { RotateCcw } from "lucide-react";
import { Button } from "./Button";

type State = { hasError: boolean };

export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error(error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="mx-auto mt-24 max-w-md rounded-lg border border-white/10 bg-zinc-900 p-6 text-center">
          <h1 className="text-lg font-semibold text-zinc-50">Something went wrong</h1>
          <p className="mt-2 text-sm text-zinc-400">Refresh the workspace and try the action again.</p>
          <Button className="mt-5" icon={<RotateCcw size={16} />} onClick={() => this.setState({ hasError: false })}>
            Retry
          </Button>
        </div>
      );
    }
    return this.props.children;
  }
}
