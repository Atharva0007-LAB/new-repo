document.getElementById("translateBtn").addEventListener("click", async () => {
    const text = document.getElementById("inputText").value.trim();
    if (!text) return alert("Please enter a requirement!");

    const taskList = document.getElementById("taskList");
    taskList.innerHTML = "Translating...";

    try {
        const response = await fetch("/translate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        taskList.innerHTML = "";

        if (data.error) {
            alert(data.error);
            return;
        }

        data.translated_tasks.forEach(task => {
            const li = document.createElement("li");
            li.textContent = task.task;
            taskList.appendChild(li);
        });
    } catch (err) {
        alert("Server error. Using fallback.");
        taskList.innerHTML = "";
    }
});
