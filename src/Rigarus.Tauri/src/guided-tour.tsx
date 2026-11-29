import { invoke } from "@tauri-apps/api/core";
import { useEffect, useRef, useState } from "react";
import { Dialog } from "./dialog";
import {
  readTour,
  saveTour,
  stepGate,
  tourStep,
  tourSteps,
  type TourDestination,
  type TourExit,
} from "./guided-tour-state";

export function GuidedTourHost({
  replay,
  onNavigate,
}: {
  replay: number;
  onNavigate: (destination: TourDestination) => void;
}) {
  const [phase, setPhase] = useState<
    "checking" | "waiting" | "open" | "idle" | "error"
  >("checking");
  const [retry, setRetry] = useState(0);
  const [warning, setWarning] = useState("");
  const previous = useRef<HTMLElement | null>(null);
  useEffect(() => {
    let active = true;
    const marker = readTour(() => localStorage);
    if (!replay && marker.dismissed) {
      setPhase("idle");
      return;
    }
    setPhase("checking");
    void invoke("desktop_ready")
      .then(() => {
        if (active) setPhase("waiting");
      })
      .catch(() => {
        if (active) setPhase("error");
      });
    return () => {
      active = false;
    };
  }, [replay, retry]);

  useEffect(() => {
    if (phase !== "waiting") return;
    let opened = false;
    function openWhenFree() {
      if (opened || document.querySelector("dialog[open]")) return;
      opened = true;
      previous.current = document.activeElement as HTMLElement | null;
      setPhase("open");
    }
    const observer = new MutationObserver(openWhenFree);
    observer.observe(document.body, {
      subtree: true,
      childList: true,
      attributes: true,
      attributeFilter: ["open"],
    });
    openWhenFree();
    return () => observer.disconnect();
  }, [phase]);

  function exit(status: TourExit, destination?: TourDestination) {
    if (!saveTour(() => localStorage, status)) {
      setWarning(
        "Tour preference could not be saved. The tour may appear next launch; the workspace remains available.",
      );
    } else setWarning("");
    setPhase("idle");
    if (destination) onNavigate(destination);
    requestAnimationFrame(() => {
      const fallback = document.getElementById("open-help");
      const prior = previous.current;
      const returnTarget =
        prior?.isConnected &&
        prior.tabIndex >= 0 &&
        prior.getClientRects().length &&
        !prior.matches(":disabled")
          ? prior
          : fallback;
      returnTarget?.focus();
    });
  }
  return (
    <>
      {phase === "error" && (
        <div className="tour-notice" role="status">
          Guided Tour is waiting for the local service. No feature readiness was
          assumed.
          <button onClick={() => setRetry((n) => n + 1)}>
            Retry tour readiness
          </button>
        </div>
      )}
      {warning && (
        <div className="tour-notice" role="status">
          {warning}
          <button onClick={() => setWarning("")}>Dismiss tour notice</button>
        </div>
      )}
      {phase === "open" && <GuidedTour onExit={exit} />}
    </>
  );
}

function GuidedTour({
  onExit,
}: {
  onExit: (status: TourExit, destination?: TourDestination) => void;
}) {
  const [step, setStep] = useState(0);
  const gate = useRef(stepGate());
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus();
  }, [step]);
  const item = tourSteps[step];
  function move(direction: -1 | 1) {
    if (gate.current(performance.now()))
      setStep((old) => tourStep(old, direction));
  }
  return (
    <Dialog
      title="Welcome to Rigarus Dispatch"
      className="guided-tour-dialog"
      containFocus
      initialFocus="#tour-step-heading"
      onClose={() => onExit("dismissed")}
    >
      <div
        className="tour-progress"
        role="status"
        aria-live="polite"
        aria-atomic="true"
      >
        Step {step + 1} of {tourSteps.length}
      </div>
      <div className="tour-copy" key={step}>
        <h3 id="tour-step-heading" ref={heading} tabIndex={-1}>
          Step {step + 1} of {tourSteps.length} — {item.title}
        </h3>
        <p>{item.intro}</p>
        <h4>What you can do</h4>
        <p>{item.what}</p>
        <h4>How to use it</h4>
        <p>{item.how}</p>
        <aside className="tour-safety" aria-label="Safety and current limits">
          <strong>Keep in mind</strong>
          <p>{item.safety}</p>
        </aside>
        {item.links.length > 0 && (
          <div className="tour-links">
            <p>
              View a section to leave this tour safely. Return through Help →
              Restart Guided Tour.
            </p>
            {item.links.map((link) => (
              <button
                className="secondary-button"
                key={link.destination}
                onClick={() => onExit("dismissed", link.destination)}
              >
                {link.label}
              </button>
            ))}
          </div>
        )}
      </div>
      <div
        className="tour-footer"
        onKeyDown={(event) => {
          if (event.repeat && ["Enter", " "].includes(event.key))
            event.preventDefault();
        }}
      >
        <button className="secondary-button" onClick={() => onExit("skipped")}>
          Skip Tour
        </button>
        <div className="tour-linear">
          <button
            className="secondary-button"
            disabled={step === 0}
            onClick={() => move(-1)}
          >
            Previous
          </button>
          {step === tourSteps.length - 1 ? (
            <button onClick={() => onExit("completed")}>Finish Tour</button>
          ) : (
            <button onClick={() => move(1)}>Next</button>
          )}
        </div>
      </div>
    </Dialog>
  );
}
