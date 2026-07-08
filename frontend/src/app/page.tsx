"use client";

/**
 * Root page: thin orchestrator wiring `useExtract`'s state machine to
 * the four state components. Contains no business logic of its own —
 * every phase transition lives in `useExtract`, every visual concern
 * lives in the state components themselves.
 */

import { useExtract } from "@/hooks/useExtract";
import { Header } from "@/components/layout/Header";
import { EmptyState } from "@/components/states/EmptyState";
import { LoadingState } from "@/components/states/LoadingState";
import { ErrorState } from "@/components/states/ErrorState";
import { SuccessState } from "@/components/states/SuccessState";

export default function Home() {
  const { state, upload, reset } = useExtract();

  return (
    <div className="min-h-screen">
      <Header />

      <main className="mx-auto w-full max-w-6xl px-6 py-8">
        {state.phase === "idle" && <EmptyState onFileSelected={upload} />}

        {(state.phase === "uploading" || state.phase === "processing") && (
          <LoadingState
            phase={state.phase}
            progress={state.phase === "uploading" ? state.progress : undefined}
            fileName={state.fileName}
          />
        )}

        {state.phase === "error" && (
          <ErrorState error={state.error} fileName={state.fileName} onRetry={reset} />
        )}

        {state.phase === "success" && (
          <SuccessState
            result={state.result}
            previewUrl={state.previewUrl}
            fileName={state.fileName}
            onReset={reset}
          />
        )}
      </main>
    </div>
  );
}
