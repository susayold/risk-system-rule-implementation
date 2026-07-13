window.PORTFOLIO_PROJECTS = {
  "6": {
    number: "06",
    status: "Completed | Rules and testing validated",
    statusClass: "complete",
    accent: "#a66b13",
    category: "Risk Systems & Change Governance",
    title: "Risk System Rule Implementation",
    thesis: "A governance bridge from PD and cutoff outputs produced by the Credit Risk Decision Engine into controlled credit policy rules, impact simulation, BRD requirements, UAT/SIT, release control, rollback and post-implementation monitoring.",
    tags: ["Credit policy", "Decision rules", "BRD", "UAT/SIT", "Impact analysis", "Release control", "Rollback", "Monitoring"],
    metrics: [
      { value: "1.292M", label: "Scored matured accounts" },
      { value: "14.64%", label: "Candidate approved bad rate" },
      { value: "49.96%", label: "Lower auto-approved routed EL" },
      { value: "64.07%", label: "Bad capture outside approval" },
      { value: "88/88", label: "Validation checks passed" }
    ],
    business: {
      question: "If Risk tightens the PD approval cutoff, how do approval, approved bad rate, auto-approved routed EL, bad capture and manual-review workload change, and what controls are required to release the rule safely?",
      context: "A scorecard has no operational value until policy rules, boundaries, exception handling, priority, testing, release ownership and rollback triggers are explicit.",
      output: "Five scenario simulations, a controlled-pilot recommendation, BRD, rule matrix, assumption register, traceability, UAT/SIT evidence, release/rollback and post-release monitoring."
    },
    dataLayers: [
      { meta: "Frozen source", title: "Credit Risk Decision Engine scorecard output", text: "Account-level formula-first PD, score bands and cutoff evidence remain closed; this rule-implementation project does not reopen model methodology." },
      { meta: "Policy input", title: "1,291,521 matured booked accounts", text: "PD, bad flag, EAD, LGD, risk grade, DTI, FICO, income, amount and purpose support impact simulation." },
      { meta: "Rules", title: "Decision and exception hierarchy", text: "Invalid scores enter an exception queue; missing scores route to manual review; overlays precede normal cutoff rules." },
      { meta: "Governance", title: "Testing and release evidence", text: "BRD, traceability, UAT/SIT, evidence ownership, checklist, rollback, incident and RCA artifacts define implementation control." }
    ],
    formulas: [
      { name: "Approval rate", expression: "Approval Rate = Approved Accounts / Total Scored Accounts", meaning: "Measures business volume retained by each policy.", use: "Risk-growth trade-off." },
      { name: "Approved bad rate", expression: "Approved Bad Rate = Bad Approved Accounts / Approved Accounts", meaning: "Measures observed portfolio quality inside the approved population.", use: "Primary credit-risk appetite metric." },
      { name: "Bad capture", expression: "Bad Capture = Bad accounts in Review or Decline / Total Bad Accounts", meaning: "Measures how much historical bad outcome is moved outside straight-through approval.", use: "Policy effectiveness." },
      { name: "Auto-approved routed EL", expression: "Auto-approved routed EL = SUM(PD x LGD x EAD) for auto-approved accounts", meaning: "Measures analytical EL units retained in the straight-through approval route after policy.", use: "Policy-routing impact, not realised portfolio-loss reduction." },
      { name: "Manual review increase", expression: "Increase = (New review volume - Current review volume) / Current review volume", meaning: "Quantifies operational demand relative to the current 25% policy.", use: "Capacity sign-off and phased rollout." }
    ],
    process: [
      { title: "Lock the input contract", text: "Require ID, PD, outcome, EAD/LGD and policy segmentation fields; document optional term and all fallbacks.", evidence: "Portable input and assumption register" },
      { title: "Define baseline and scenarios", text: "Set current 25%, candidate 20%, conservative 15%, segment overlay and 30% decline-threshold sensitivity.", evidence: "Five reproducible rule sets" },
      { title: "Apply priority and boundaries", text: "Evaluate invalid/missing score, hard override, hold, segment overlay, cutoff and default assignment in order.", evidence: "Rule matrix and exact boundary cases" },
      { title: "Quantify portfolio and workload impact", text: "Measure approval, bad rate, capture, EAD, auto-approved routed EL, review volume, hours and customer-experience proxies.", evidence: "Scenario and segment impact reports" },
      { title: "Choose a controlled candidate", text: "Compare risk appetite, expected-loss benefit, approval drop and operational capacity rather than selecting the tightest cutoff automatically.", evidence: "20% controlled-pilot recommendation" },
      { title: "Translate into implementation evidence", text: "Write BRD requirements, traceability, UAT/SIT, test evidence, release owners, rollback triggers and incident/RCA procedures.", evidence: "21 UAT and 9 SIT cases" },
      { title: "Validate and package", text: "Reconcile to cutoff evidence from the Credit Risk Decision Engine, then verify decision totals, exceptions, boundaries, paths and artifact completeness.", evidence: "88/88 validation checks" }
    ],
    resultTables: [
      {
        title: "Policy scenario impact",
        note: "Original 35% decline boundary creates zero direct declines in this booked population; Scenario 4 uses a 30% sensitivity to test real decline routing.",
        headers: ["Scenario", "Approve", "Review", "Decline", "Approved bad rate", "Auto-approved routed EL"],
        rows: [
          ["Current 25%", "79.79%", "20.21%", "0.00%", "17.64%", "1.022B routed EL units"],
          ["Candidate 20%", "49.47%", "50.53%", "0.00%", "14.64%", "511.3M routed EL units"],
          ["Conservative 15%", "29.44%", "70.56%", "0.00%", "12.13%", "252.3M routed EL units"],
          ["20% + DTI/FICO overlay", "49.16%", "50.84%", "0.00%", "14.61%", "507.8M routed EL units"],
          ["20% + 30% decline sensitivity", "49.47%", "40.42%", "10.11%", "14.64%", "511.3M routed EL units"]
        ]
      },
      {
        title: "Risk-appetite trade-off for the 20% candidate",
        note: "The candidate improves risk metrics but breaches approval-drop and manual-review capacity limits, so it is a controlled pilot, not an unconditional release.",
        headers: ["Criterion", "Candidate result", "Target", "Status"],
        rows: [
          ["Approved bad rate", "14.64%", "<= 16%", "PASS"],
          ["Auto-approved routed EL reduction", "49.96%", ">= 10% if possible", "PASS"],
          ["Approval-rate change", "-30.32 pp", "Not worse than -15 pp", "BREACH"],
          ["Manual-review volume increase", "+150.02%", "Not above +50%", "BREACH"],
          ["Bad-capture improvement", "+33.88 pp", "Improve materially", "PASS"]
        ]
      },
      {
        title: "Rule boundaries",
        note: "Exact inclusivity and exception routing are part of UAT, not left to developer interpretation.",
        headers: ["Condition", "Decision", "Priority"],
        rows: [
          ["PD is null", "Manual Review - Data Exception", "0"],
          ["PD < 0 or PD > 1", "Exception Queue - Invalid Score", "0"],
          ["Candidate: PD <= 20%", "Approve", "4"],
          ["Candidate: 20% < PD <= 35%", "Manual Review", "4"],
          ["Candidate: PD > 35%", "Decline", "4"],
          ["PD <= 20% and high DTI or low FICO", "Manual Review overlay", "3"]
        ]
      }
    ],
    alerts: [
      { tone: "red", text: "The 20% candidate breaches the -15 pp approval-drop limit and +50% manual-review capacity limit." },
      { tone: "amber", text: "A phased pilot needs Operations capacity sign-off, review-outcome monitoring and rollback triggers." },
      { tone: "info", text: "Zero decline under the 35% boundary reflects the historical booked PD range, not an invalid decline rule." },
      { tone: "info", text: "Customer experience and workload are proxies based on decision volumes and 10 minutes per review case." }
    ],
    decision: {
      finding: "The 20% policy cuts approved bad rate by about 3.0 percentage points and produces 49.96% lower auto-approved routed EL versus baseline, while improving bad capture by 33.9 points. It also removes 30.3 points of approval and increases manual-review volume by 150%, so capacity is the binding constraint.",
      recommendation: "Treat 20% as a controlled pilot candidate only. Phase rollout, secure Operations sign-off, monitor approval and queue outcomes, retain rollback triggers and do not interpret the booked-account backtest as full applicant-level production impact."
    },
    charts: [],
    validation: {
      headline: "Policy, boundary, reconciliation and test controls passed with complete traceability.",
      cards: [
        { title: "Validation", text: "88 of 88 checks passed." },
        { title: "Reconciliation", text: "The 25%, 20% and 15% scenario outputs reconcile to cutoff evidence from the Credit Risk Decision Engine." },
        { title: "UAT", text: "21 of 21 cases passed, including missing and scale-invalid PD paths." },
        { title: "SIT", text: "9 of 9 integration scenarios passed with traceable evidence ownership." }
      ]
    },
    limitations: [
      "The impact study is a historical accepted/booked-account backtest, not a full applicant-level approval simulation.",
      "Rejected applicants have no observed repayment outcomes and are not included in outcome-based policy impact.",
      "No real LOS access, live rule deployment, production fraud hold or organisational release sign-off is claimed.",
      "Customer-experience impact and operations workload use decision-volume proxies and an assumed 10 minutes per manual review.",
      "The 20% scenario is a controlled pilot candidate because business-capacity limits are breached."
    ],
    employerValues: [
      { title: "Model to rule", text: "PD and cutoff logic are translated into exact, prioritized and testable decision requirements." },
      { title: "Impact judgment", text: "Risk benefit, growth cost and operational workload are quantified before release." },
      { title: "Change control", text: "BRD traceability, UAT/SIT, ownership, rollback and post-release monitoring form a controlled change process." }
    ],
    artifacts: [
      { label: "Risk System Rule Implementation README", type: "MD", href: "evidence/project-6/README.md", detail: "Scenario results and implementation position" },
      { label: "Business requirement document", type: "MD", href: "evidence/project-6/business_requirement_document.md", detail: "Rules, boundaries and acceptance criteria" },
      { label: "Policy recommendation memo", type: "MD", href: "evidence/project-6/policy_recommendation_memo.md", detail: "Controlled-pilot recommendation" },
      { label: "Validation report", type: "MD", href: "evidence/project-6/validation_report.md", detail: "88/88 final result" },
      { label: "Scenario impact summary", type: "CSV", href: "evidence/project-6/policy_scenario_impact_summary.csv", detail: "Account and metric-level policy evidence" }
    ],
    next: { href: "index.html#projects", label: "Back to portfolio", title: "Compare all projects" }
  }
};
