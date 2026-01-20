async function login() {
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const res = await fetch("/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ username, password })
    });

    if (res.ok) {
        window.location.href = "/dashboard";
    } else {
        document.getElementById("msg").innerText = "Invalid credentials";
    }
}

async function signup() {
    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const res = await fetch("/signup", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ username, password })
    });

    document.getElementById("msg").innerText =
        res.ok ? "Signup successful. Login now." : "User already exists";
}

async function postConfession() {
    const content = document.getElementById("confession").value;

    const res = await fetch("/confess", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ content })
    });

    if (res.ok) {
        document.getElementById("confession").value = "";
        loadConfessions();
    }
}

async function loadConfessions() {
    const res = await fetch("/confessions");
    const data = await res.json();

    const container = document.getElementById("confessions");
    container.innerHTML = "";

    data.forEach(c => {
        const div = document.createElement("div");
        div.className = "confession";
        div.innerText = c.content;
        container.appendChild(div);
    });
}

if (window.location.pathname === "/dashboard") {
    loadConfessions();
}
