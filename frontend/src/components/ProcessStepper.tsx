const steps = ["Upload", "Check", "Analysis setup", "Analytics", "Explanation", "Report"];

export function ProcessStepper({ activeStep }: { activeStep: number }) {
  return (
    <div className="stepper">
      {steps.map((step, index) => (
        <div key={step} className={index <= activeStep ? "step active" : "step"}>
          <span>{index + 1}</span>
          <p>{step}</p>
        </div>
      ))}
    </div>
  );
}
