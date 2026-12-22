// The question editor used by the Question bank page and the Quizzes page:
// question type, an options list with an "Add option" button, and the correct answer(s).
const LETTERS = "ABCDEF";
const MAX_OPTIONS = LETTERS.length;
const MIN_OPTIONS = 2;
const TYPE_NAMES = { single: "One answer", multiple: "Multiple answers", truefalse: "True / False" };
const HINTS = {
  single: "Pick the round button next to the one correct answer.",
  multiple: "Tick the square box next to every correct answer (at least two).",
  truefalse: "Pick the correct answer.",
};

// For example "A. def, B. int"
function correctText(q) {
  return q.correct.map((letter) => `${letter}. ${q.options[LETTERS.indexOf(letter)]}`).join(", ");
}

function optionsEditor() {
  const typeSelect = document.getElementById("question_type");
  const box = document.getElementById("options");
  const addButton = document.getElementById("add-option");
  const hint = document.getElementById("options-hint");
  let previous = "single";

  const rows = () => [...box.children];

  function refresh() {
    const kind = typeSelect.value;
    const fixed = kind === "truefalse";
    let seenCorrect = false;
    rows().forEach((row, i) => {
      const [marker, letter, text, remove] = row.children;
      marker.type = kind === "multiple" ? "checkbox" : "radio";
      if (kind !== "multiple" && marker.checked) {
        if (seenCorrect) marker.checked = false;  // only one answer is allowed
        seenCorrect = true;
      }
      letter.textContent = LETTERS[i] + ".";
      text.readOnly = fixed;
      remove.hidden = fixed || rows().length <= MIN_OPTIONS;
    });
    addButton.hidden = fixed || rows().length >= MAX_OPTIONS;
    hint.textContent = HINTS[kind];
  }

  function addRow(value = "", correct = false) {
    const marker = document.createElement("input");
    marker.name = "correct-option";
    marker.title = "Mark as correct";
    marker.checked = correct;
    const text = document.createElement("input");
    text.type = "text";
    text.maxLength = 255;
    text.required = true;
    text.placeholder = "Option text";
    text.value = value;
    const row = document.createElement("div");
    row.className = "option-row";
    const remove = button("✕", () => { row.remove(); refresh(); }, "chip-delete");
    remove.title = "Remove this option";
    row.append(marker, make("strong", ""), text, remove);
    box.append(row);
    refresh();
  }

  function setRows(texts, correct = []) {
    box.replaceChildren();
    texts.forEach((value, i) => addRow(value, correct.includes(LETTERS[i])));
  }

  typeSelect.onchange = () => {
    if (typeSelect.value === "truefalse") setRows(["True", "False"]);
    else if (previous === "truefalse") setRows(["", "", "", ""]);
    else refresh();
    previous = typeSelect.value;
  };
  addButton.onclick = () => {
    addRow();
    box.lastElementChild.children[2].focus();
  };

  const editor = {
    reset() {
      typeSelect.value = previous = "single";
      setRows(["", "", "", ""]);
    },
    load(q) {
      typeSelect.value = previous = q.question_type;
      setRows(q.options, q.correct);
    },
    read() {
      const list = rows();
      return {
        question_type: typeSelect.value,
        options: list.map((row) => row.children[2].value),
        correct: list.map((row, i) => (row.children[0].checked ? LETTERS[i] : null)).filter(Boolean),
      };
    },
  };
  editor.reset();
  return editor;
}
