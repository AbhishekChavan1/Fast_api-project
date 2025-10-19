const API_URL = "http://localhost:8000";
let authToken = localStorage.getItem("authToken");
let currentUser = null;
let allTasks = [];
let filteredTasks = [];
let currentFilter = "all";

// Initialize the app
document.addEventListener("DOMContentLoaded", () => {
    if (authToken) {
        showAppScreen();
        loadTasks();
    } else {
        showAuthScreen();
    }
    setupEventListeners();
});

// Setup Event Listeners
function setupEventListeners() {
    // Auth Tab Toggle
    document.getElementById("login-tab").addEventListener("click", () => toggleAuthTab("login"));
    document.getElementById("register-tab").addEventListener("click", () => toggleAuthTab("register"));

    // Auth Forms
    document.getElementById("login-form").addEventListener("submit", handleLogin);
    document.getElementById("register-form").addEventListener("submit", handleRegister);

    // Task Management
    document.getElementById("task-form").addEventListener("submit", handleAddTask);

    // Filters
    document.getElementById("filter-all").addEventListener("click", () => filterTasks("all"));
    document.getElementById("filter-active").addEventListener("click", () => filterTasks("active"));
    document.getElementById("filter-completed").addEventListener("click", () => filterTasks("completed"));

    // Logout
    document.getElementById("logout-btn").addEventListener("click", handleLogout);
}

// Auth Tab Toggle
function toggleAuthTab(tab) {
    document.querySelectorAll(".auth-tab").forEach(el => el.classList.remove("active"));
    document.querySelectorAll(".auth-form").forEach(el => el.classList.remove("active"));

    if (tab === "login") {
        document.getElementById("login-tab").classList.add("active");
        document.getElementById("login-form").classList.add("active");
    } else {
        document.getElementById("register-tab").classList.add("active");
        document.getElementById("register-form").classList.add("active");
    }
}

// Handle Login
async function handleLogin(e) {
    e.preventDefault();
    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;
    const errorDiv = document.getElementById("login-error");

    // Clear any previous errors
    errorDiv.classList.remove("show");

    // Validation
    if (!email || !password) {
        showError(errorDiv, "Email and password are required");
        return;
    }

    try {
        console.log("Sending login request for:", email);
        const response = await fetch(`${API_URL}/auth/login`, {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        console.log("Login response status:", response.status);
        const data = await response.json();
        console.log("Login data:", data);

        if (response.ok) {
            authToken = data.access_token;
            currentUser = data.user;
            localStorage.setItem("authToken", authToken);
            localStorage.setItem("user", JSON.stringify(currentUser));
            showAppScreen();
            loadTasks();
            document.getElementById("login-form").reset();
            errorDiv.classList.remove("show");
        } else {
            const errorMessage = data.detail || data.message || "Login failed. Please check your credentials.";
            showError(errorDiv, errorMessage);
        }
    } catch (error) {
        console.error("Login error:", error);
        showError(errorDiv, "Connection error. Make sure the server is running at " + API_URL);
    }
}

// Handle Register
async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById("register-username").value.trim();
    const email = document.getElementById("register-email").value.trim();
    const password = document.getElementById("register-password").value;
    const confirmPassword = document.getElementById("register-confirm").value;
    const errorDiv = document.getElementById("register-error");

    // Clear any previous errors
    errorDiv.classList.remove("show");

    // Validation
    if (!username || !email || !password) {
        showError(errorDiv, "All fields are required");
        return;
    }

    if (password !== confirmPassword) {
        showError(errorDiv, "Passwords do not match");
        return;
    }

    if (password.length < 6) {
        showError(errorDiv, "Password must be at least 6 characters");
        return;
    }

    // Email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
        showError(errorDiv, "Please enter a valid email address");
        return;
    }

    try {
        console.log("Sending register request...", { username, email });
        const response = await fetch(`${API_URL}/auth/register`, {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify({ username, email, password, is_active: true })
        });

        console.log("Register response status:", response.status);
        console.log("Register response headers:", response.headers);
        
        const data = await response.json();
        console.log("Register data:", data);

        if (response.ok) {
            // Auto-login after registration
            authToken = data.access_token;
            currentUser = data.user;
            localStorage.setItem("authToken", authToken);
            localStorage.setItem("user", JSON.stringify(currentUser));
            showAppScreen();
            loadTasks();
            document.getElementById("register-form").reset();
            errorDiv.classList.remove("show");
        } else {
            const errorMessage = data.detail || data.message || "Registration failed. Please try again.";
            showError(errorDiv, errorMessage);
        }
    } catch (error) {
        console.error("Register error:", error);
        showError(errorDiv, "Connection error. Make sure the server is running at " + API_URL);
    }
}

// Handle Logout
function handleLogout() {
    authToken = null;
    currentUser = null;
    allTasks = [];
    localStorage.removeItem("authToken");
    localStorage.removeItem("user");
    showAuthScreen();
    document.getElementById("login-form").reset();
    document.getElementById("register-form").reset();
}

// Handle Add Task
async function handleAddTask(e) {
    e.preventDefault();
    const title = document.getElementById("task-title").value.trim();
    const description = document.getElementById("task-desc").value.trim();
    const errorDiv = document.getElementById("task-form-error");

    // Clear previous errors
    errorDiv.classList.remove("show");

    // Validation
    if (!title) {
        showError(errorDiv, "Task title is required");
        return;
    }

    // Get current user from localStorage if not set
    if (!currentUser) {
        currentUser = JSON.parse(localStorage.getItem("user") || "{}");
    }

    try {
        console.log("Creating task:", { title, description, owner_id: currentUser.id });
        const response = await fetch(`${API_URL}/tasks`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${authToken}`
            },
            body: JSON.stringify({
                id: null,
                title: title,
                description: description || "",
                completed: false,
                owner_id: currentUser.id
            })
        });

        console.log("Task creation response:", response.status);
        
        if (response.ok) {
            const task = await response.json();
            console.log("Task created:", task);
            allTasks.push(task);
            filterTasks(currentFilter);
            document.getElementById("task-form").reset();
            errorDiv.classList.remove("show");
        } else {
            const data = await response.json();
            console.error("Task creation failed:", data);
            showError(errorDiv, data.detail || "Failed to add task");
        }
    } catch (error) {
        console.error("Add task error:", error);
        showError(errorDiv, "Connection error. Please try again.");
    }
}

// Load Tasks
async function loadTasks() {
    try {
        const response = await fetch(`${API_URL}/tasks`, {
            headers: {
                "Authorization": `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            allTasks = await response.json();
            filterTasks(currentFilter);
        } else {
            console.error("Failed to load tasks");
        }
    } catch (error) {
        console.error("Load tasks error:", error);
    }
}

// Filter Tasks
function filterTasks(filter) {
    currentFilter = filter;
    
    // Update filter button UI
    document.querySelectorAll(".filter-btn").forEach(btn => btn.classList.remove("active"));
    document.getElementById(`filter-${filter}`).classList.add("active");

    // Filter tasks
    if (filter === "active") {
        filteredTasks = allTasks.filter(task => !task.completed);
    } else if (filter === "completed") {
        filteredTasks = allTasks.filter(task => task.completed);
    } else {
        filteredTasks = allTasks;
    }

    renderTasks();
}

// Update Stats
function updateStats() {
    const total = allTasks.length;
    const active = allTasks.filter(t => !t.completed).length;
    const completed = allTasks.filter(t => t.completed).length;
    
    document.getElementById("stat-total").textContent = total;
    document.getElementById("stat-active").textContent = active;
    document.getElementById("stat-completed").textContent = completed;
}

// Render Tasks
function renderTasks() {
    const taskList = document.getElementById("task-list");
    taskList.innerHTML = "";
    
    // Update stats whenever tasks are rendered
    updateStats();

    if (filteredTasks.length === 0) {
        const message = currentFilter === "all" ? "No tasks yet. Create your first task!" :
                       currentFilter === "active" ? "No active tasks. Great job!" :
                       "No completed tasks yet. Start checking off your tasks!";
        taskList.innerHTML = `<div class="empty-state">${message}</div>`;
        return;
    }

    filteredTasks.forEach(task => {
        const li = document.createElement("li");
        li.className = `task-item ${task.completed ? "completed" : ""}`;
        const createdDate = task.created_at ? new Date(task.created_at).toLocaleDateString() : new Date().toLocaleDateString();
        li.innerHTML = `
            <div class="task-content">
                <div class="task-title">${escapeHtml(task.title)}</div>
                <div class="task-description">${escapeHtml(task.description || "No description")}</div>
                <div class="task-date">📅 ${createdDate}</div>
            </div>
            <div class="task-actions">
                <button class="btn-complete" onclick="toggleTaskComplete(${task.id})">
                    ${task.completed ? "↩ Undo" : "✓ Complete"}
                </button>
                <button class="btn-delete" onclick="deleteTask(${task.id})">🗑 Delete</button>
            </div>
        `;
        taskList.appendChild(li);
    });
}

// Toggle Task Complete
async function toggleTaskComplete(taskId) {
    const task = allTasks.find(t => t.id === taskId);
    if (!task) return;

    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${authToken}`
            },
            body: JSON.stringify({
                ...task,
                completed: !task.completed
            })
        });

        if (response.ok) {
            const updatedTask = await response.json();
            const index = allTasks.findIndex(t => t.id === taskId);
            allTasks[index] = updatedTask;
            filterTasks(currentFilter);
        } else {
            console.error("Failed to update task");
        }
    } catch (error) {
        console.error("Toggle task error:", error);
    }
}

// Delete Task
async function deleteTask(taskId) {
    if (!confirm("Are you sure you want to delete this task?")) return;

    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: "DELETE",
            headers: {
                "Authorization": `Bearer ${authToken}`
            }
        });

        if (response.ok) {
            allTasks = allTasks.filter(t => t.id !== taskId);
            filterTasks(currentFilter);
        } else {
            alert("Failed to delete task");
        }
    } catch (error) {
        console.error("Delete task error:", error);
        alert("Error deleting task");
    }
}

// Show/Hide Screens
function showAuthScreen() {
    document.getElementById("auth-screen").style.display = "flex";
    document.getElementById("app-screen").style.display = "none";
}

function showAppScreen() {
    document.getElementById("auth-screen").style.display = "none";
    document.getElementById("app-screen").style.display = "block";
    
    // Load user info
    const user = JSON.parse(localStorage.getItem("user") || "{}");
    const username = user.username || "User";
    document.getElementById("user-name").textContent = username;
    document.getElementById("user-initial").textContent = username.charAt(0).toUpperCase();
    
    // Update stats
    updateStats();
}

// Helper Functions
function showError(element, message) {
    element.textContent = message;
    element.classList.add("show");
    setTimeout(() => {
        element.classList.remove("show");
    }, 5000);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}