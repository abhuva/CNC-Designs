// The unfiltered HTML remains readable without JavaScript.
const projects = document.querySelector("#projects");
const filters = projects.querySelector(".filters");
const category = filters.querySelector(".category");
const stage = filters.querySelector(".stage");
const empty = projects.querySelector(".empty");
const buttons = filters.querySelector(".categories");

// On wider screens expose the category choices side by side.
for (const option of category.options) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = option.text;
  button.value = option.value;
  button.addEventListener("click", () => {
    category.value = option.value;
    filter();
  });
  buttons.append(button);
}

function show() {
  for (const button of buttons.children) {
    button.setAttribute("aria-pressed", String(button.value === category.value));
  }
  let total = 0;
  for (const group of projects.querySelectorAll("[data-stage]")) {
    let count = 0;
    for (const card of group.querySelectorAll("[data-categories]")) {
      card.hidden = !!category.value && !card.dataset.categories.split(" ").includes(category.value);
      if (!card.hidden) count++;
    }
    group.hidden = !count || (stage.value !== "" && group.dataset.stage !== stage.value);
    group.querySelector("h2 span").textContent = count;
    if (!group.hidden) total += count;
  }
  empty.hidden = total > 0;
  projects.querySelector('[role="status"]').textContent =
    total === 1 ? "1 project" : total + " projects";
}

function filter() {
  show();
  const url = new URL(location.href);
  for (const [key, value] of [["category", category.value], ["stage", stage.value]]) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  history.replaceState(null, "", url);
}

filters.addEventListener("change", filter);
empty.querySelector("button").addEventListener("click", () => {
  category.value = stage.value = "";
  filter();
  (category.offsetWidth ? category : buttons.firstElementChild).focus();
});

const params = new URLSearchParams(location.search);
category.value = params.get("category") || "";
stage.value = params.get("stage") || "";
if (category.selectedIndex < 0) category.selectedIndex = 0;
if (stage.selectedIndex < 0) stage.selectedIndex = 0;
show();
filters.hidden = false;
