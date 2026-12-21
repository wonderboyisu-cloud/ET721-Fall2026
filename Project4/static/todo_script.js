// load all tasks
function loadTasks() {
    fetch("/get_tasks")
        .then(response => response.json())
        .then(tasks => {
            const list = document.getElementById("taskList");
            list.innerHTML = "";
            tasks.forEach(createTaskElement);
        })
        .catch(error => console.error("Error loading tasks:", error));
}

// load all tasks when page loads
window.onload = loadTasks;

function addTask() {
    const input = document.getElementById("taskInput");
    const task = input.value.trim();

    if (task === "") return;

    fetch("/add_task", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({task, category: document.getElementById("category").value})
    })
    .then(() => {
        input.value = "";
        loadTasks();
    })
    .catch(error => console.error("Error adding task:", error));
}

function createTaskElement(t) {
    const li = document.createElement("li");
    li.className = "task-item";
    li.textContent = `${t.done ? "✅ " : ""}${t.task} [${t.category}] `;
    const button = (label, action) => {
        const b = document.createElement("button");
        b.textContent = label;
        b.onclick = action;
        li.appendChild(b);
    };
    const update = data => fetch("/update_task", {method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: t.id, ...data})}).then(loadTasks);
    button(t.done ? "Undo" : "Complete", () => update({done: !t.done}));
    button("Edit", () => { const text = prompt("Edit task", t.task); if (text) update({task: text}); });
    button("❌", () => deleteTask(t.id));
    document.getElementById("taskList").appendChild(li);
}

function deleteTask(id) {
    fetch("/delete_task", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: id })
    })
    .then(() => loadTasks())
    .catch(error => console.error("Error deleting task:", error));
}




















