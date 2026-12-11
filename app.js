const goals = {
  data: {
    name: "Data literacy",
    skills: [
      { id: "spreadsheets", name: "Spreadsheet analysis", practice: [
        "Enter ten sample expenses into a spreadsheet. Calculate the total and average using formulas.",
        "Group the expenses by category and use a pivot table to compare category totals."
      ] },
      { id: "charts", name: "Data visualization", practice: [
        "Chart five monthly totals with a line chart. Label both axes and describe the trend in one sentence.",
        "Compare two series on one chart and explain which design choice makes the comparison easiest."
      ] },
      { id: "interpretation", name: "Interpreting results", practice: [
        "Compare two sample conversion rates. Write down each numerator and denominator before drawing a conclusion.",
        "Describe a plausible confounding factor and identify what additional data would help test it."
      ] }
    ]
  },
  communication: {
    name: "Workplace communication",
    skills: [
      { id: "writing", name: "Clear writing", practice: [
        "Rewrite a project update in three sentences covering status, the next step, and its owner.",
        "Write two versions of an update for different audiences and explain what each audience needs to know."
      ] },
      { id: "listening", name: "Active listening", practice: [
        "After a conversation, summarize what you heard and ask one open question to confirm your understanding.",
        "Practice summarizing two viewpoints in a disagreement and check what each person would change in your summary."
      ] },
      { id: "feedback", name: "Giving feedback", practice: [
        "Draft feedback that describes a specific situation, observed behavior, and its impact.",
        "Role-play a feedback conversation and agree on one concrete follow-up action with a review date."
      ] }
    ]
  },
  projects: {
    name: "Project planning",
    skills: [
      { id: "scope", name: "Scoping work", practice: [
        "Write a one-paragraph scope for a small project, including one measurable outcome.",
        "Set acceptance criteria for three deliverables and record the assumptions behind each."
      ] },
      { id: "priorities", name: "Prioritization", practice: [
        "Rank five tasks by impact and effort. Explain why your first task should come first.",
        "Map dependencies for the ranked tasks and adjust your order where a prerequisite changes the schedule."
      ] },
      { id: "risk", name: "Risk management", practice: [
        "List three project risks. For each, write down a likely impact and one preventive action.",
        "Create a risk register with owners and triggers, then write a contingency plan for the highest-priority risk."
      ] }
    ]
  }
};

const storageKey = "humanova-learning-v1";
const levels = ["", "New to this", "Learning the basics", "Can work independently", "Can teach others"];
const goalInput = document.querySelector("#goal");
const ratings = document.querySelector("#ratings");
const lessons = document.querySelector("#lessons");
const storageStatus = document.querySelector("#storage-status");
const pathHeading = document.querySelector("#path-heading");
const pathDescription = document.querySelector("#path-description");

let assessments = {};
try {
  const saved = JSON.parse(localStorage.getItem(storageKey));
  if (saved && typeof saved === "object" && !Array.isArray(saved)) assessments = saved;
  if (Object.hasOwn(goals, assessments.activeGoal)) goalInput.value = assessments.activeGoal;
} catch {
  storageStatus.textContent = "Saved progress could not be loaded.";
}

function saveProgress() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(assessments));
    storageStatus.textContent = "";
  } catch {
    storageStatus.textContent = "Browser storage is unavailable. Progress will last until you leave this page.";
  }
}

function recommendedExercises(goal, skillRatings) {
  return goal.skills.map(skill => {
    const rating = Number(skillRatings?.[skill.id]);
    const version = rating >= 3 ? 1 : 0;
    return { ...skill, rating, version, exerciseId: skill.id + "-" + version };
  }).filter(skill => Number.isInteger(skill.rating) && skill.rating >= 1 && skill.rating <= 4)
    .sort((a, b) => a.rating - b.rating);
}

function renderRatings() {
  const assessment = assessments[goalInput.value];
  ratings.replaceChildren();
  for (const skill of goals[goalInput.value].skills) {
    const label = document.createElement("label");
    label.htmlFor = "rating-" + skill.id;
    label.textContent = skill.name;
    const select = document.createElement("select");
    select.id = label.htmlFor;
    select.name = skill.id;
    select.required = true;
    levels.forEach((label, index) => {
      select.add(new Option(label || "Select your confidence", index || ""));
    });
    select.value = assessment?.ratings?.[skill.id] ?? "";
    ratings.append(label, select);
  }
}

function updateProgress(exercises, completed) {
  const count = exercises.filter(exercise => completed.includes(exercise.exerciseId)).length;
  const percent = exercises.length ? Math.round(count / exercises.length * 100) : 0;
  document.querySelector("#progress-percent").textContent = percent + "%";
  document.querySelector("#progress-bar").value = percent;
  document.querySelector("#progress-detail").textContent = exercises.length
    ? count + " of " + exercises.length + " exercises completed"
    : "Complete the assessment to create your path.";
}

function renderPath() {
  const goal = goals[goalInput.value];
  const assessment = assessments[goalInput.value];
  const exercises = recommendedExercises(goal, assessment?.ratings);
  const completed = Array.isArray(assessment?.completed) ? assessment.completed : [];
  lessons.replaceChildren();
  pathHeading.textContent = exercises.length ? goal.name + " path" : "Your learning path";
  pathDescription.textContent = exercises.length
    ? "Start with the skills you rated lowest. Mark each exercise complete when you finish it."
    : "Your recommended exercises will appear here after the assessment.";

  for (const exercise of exercises) {
    const item = document.createElement("li");
    const heading = document.createElement("h3");
    heading.textContent = exercise.name;
    const instruction = document.createElement("p");
    instruction.textContent = exercise.practice[exercise.version];
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = completed.includes(exercise.exerciseId);
    const label = document.createElement("label");
    label.className = "completion";
    label.append(checkbox, "Mark complete");
    checkbox.setAttribute("aria-label", "Mark complete for " + exercise.name);
    checkbox.addEventListener("change", () => {
      const retained = completed.filter(id => id !== exercise.exerciseId);
      if (checkbox.checked) retained.push(exercise.exerciseId);
      completed.splice(0, completed.length, ...retained);
      assessment.completed = completed;
      saveProgress();
      updateProgress(exercises, completed);
    });
    item.append(heading, instruction, label);
    lessons.append(item);
  }
  updateProgress(exercises, completed);
}

goalInput.addEventListener("change", () => {
  assessments.activeGoal = goalInput.value;
  saveProgress();
  renderRatings();
  renderPath();
});

document.querySelector("#assessment-form").addEventListener("submit", event => {
  event.preventDefault();
  const goal = goalInput.value;
  const skillRatings = Object.fromEntries(new FormData(event.currentTarget));
  const exercises = recommendedExercises(goals[goal], skillRatings);
  if (exercises.length !== goals[goal].skills.length) return;
  const previous = assessments[goal]?.completed;
  const completed = Array.isArray(previous)
    ? previous.filter(id => exercises.some(exercise => exercise.exerciseId === id))
    : [];
  assessments[goal] = { ratings: skillRatings, completed };
  assessments.activeGoal = goal;
  saveProgress();
  renderPath();
  pathHeading.focus();
});

renderRatings();
renderPath();
