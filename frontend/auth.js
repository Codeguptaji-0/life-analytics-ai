const API_URL = "http://127.0.0.1:5000/api";

function toggleAuth(view) {
    const loginBox = document.getElementById('loginBox');
    const registerBox = document.getElementById('registerBox');

    if(view === 'register') {
        loginBox.style.display = 'none';
        registerBox.style.display = 'block';
    } else {
        loginBox.style.display = 'block';
        registerBox.style.display = 'none';
    }
}

document.addEventListener("DOMContentLoaded", () => {
    // Already logged in? Redirect to dashboard
    if (localStorage.getItem('token')) {
        window.location.href = 'index.html';
    }

    // Login Handle
    document.getElementById('loginForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('loginUsername').value;
        const password = document.getElementById('loginPassword').value;
        const btn = e.target.querySelector('button');
        btn.innerText = "Authenticating...";

        try {
            const res = await fetch(`${API_URL}/login`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username, password})
            });
            const data = await res.json();
            if(res.ok) {
                localStorage.setItem('token', data.token);
                localStorage.setItem('username', data.username);
                window.location.href = 'index.html';
            } else {
                alert(data.error || "Login Failed");
            }
        } catch(err) {
            alert("Network Error");
        } finally {
            btn.innerText = "Secure Login";
        }
    });

    // Register Handle
    document.getElementById('registerForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('regUsername').value;
        const email = document.getElementById('regEmail').value;
        const password = document.getElementById('regPassword').value;
        const btn = e.target.querySelector('button');
        btn.innerText = "Processing...";

        try {
            const res = await fetch(`${API_URL}/register`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username, email, password})
            });
            const data = await res.json();
            if(res.ok) {
                alert("Registration Successful! Please login.");
                toggleAuth('login');
            } else {
                alert(data.error || "Registration Failed");
            }
        } catch(err) {
            alert("Network Error");
        } finally {
            btn.innerText = "Create Account";
        }
    });
});
