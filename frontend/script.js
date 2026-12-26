
/* =========================================
   TWIGGY GENIE - COMPLETE FRONTEND JAVASCRIPT
========================================= */

const API_URL = "https://twiggy-genie-nv4f.onrender.com";

// =========================================
// AUTHENTICATION
// =========================================

const authSection = document.getElementById("authSection");
const protectedContent = document.getElementById("protectedContent");
const appNav = document.getElementById("appNav");

const loginNavBtn = document.getElementById("loginNavBtn");
const signupNavBtn = document.getElementById("signupNavBtn");
const logoutBtn = document.getElementById("logoutBtn");
const userStatus = document.getElementById("userStatus");

const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");
const authMessage = document.getElementById("authMessage");

let authToken = localStorage.getItem("authToken");
let userName = localStorage.getItem("userName");

function showAuth(type = "login") {
    authSection.hidden = false;
    protectedContent.hidden = true;

    loginForm.hidden = type !== "login";
    signupForm.hidden = type !== "signup";

    authMessage.textContent = "";
    authSection.scrollIntoView({ behavior: "smooth" });
}

function closeAuth() {
    authSection.hidden = true;
}

function updateAuthUI() {
    authToken = localStorage.getItem("authToken");
    userName = localStorage.getItem("userName");

    const loggedIn = Boolean(authToken);

    authSection.hidden = loggedIn;
    protectedContent.hidden = !loggedIn;
    appNav.hidden = !loggedIn;

    loginNavBtn.hidden = loggedIn;
    signupNavBtn.hidden = loggedIn;
    logoutBtn.hidden = !loggedIn;

    userStatus.textContent = loggedIn
        ? `Welcome, ${userName || "User"}`
        : "Guest";

    if (loggedIn) {
        loadCart();
    }
}

function logout() {
    localStorage.removeItem("authToken");
    localStorage.removeItem("userName");

    authToken = null;
    userName = null;

    updateAuthUI();
    showAuth("login");
    authMessage.textContent = "You have logged out successfully.";
}

window.showAuth = showAuth;
window.closeAuth = closeAuth;
window.logout = logout;

// =========================================
// API HELPER
// =========================================

async function apiRequest(endpoint, options = {}) {
    const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {})
    };

    const token = localStorage.getItem("authToken");

    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers
    });

    const text = await response.text();

    let data = {};

    try {
        data = text ? JSON.parse(text) : {};
    } catch {
        data = { detail: text };
    }

    if (!response.ok) {
        if (response.status === 401) {
            throw new Error("Your session has expired. Please log in again.");
        }

        const detail = data.detail || data.error || "Something went wrong.";
        throw new Error(
            typeof detail === "string" ? detail : JSON.stringify(detail)
        );
    }

    return data;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function getArray(data) {
    if (Array.isArray(data)) return data;
    if (Array.isArray(data.items)) return data.items;
    if (Array.isArray(data.results)) return data.results;
    if (Array.isArray(data.restaurants)) return data.restaurants;
    if (Array.isArray(data.dishes)) return data.dishes;
    if (Array.isArray(data.orders)) return data.orders;
    return [];
}

function showMessage(element, message, isError = false) {
    element.textContent = message;
    element.style.color = isError ? "#c0392b" : "#218838";
}

// =========================================
// LOGIN
// =========================================

loginForm.addEventListener("submit", async event => {
    event.preventDefault();

    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;

    try {
        authMessage.textContent = "Logging in...";

        const data = await apiRequest("/login", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });

        if (data.error) {
            throw new Error(data.error);
        }

        localStorage.setItem("authToken", data.token);
        localStorage.setItem("userName", data.name || "User");

        authToken = data.token;
        userName = data.name || "User";

        loginForm.reset();
        updateAuthUI();

        alert("Login successful! Welcome to Twiggy Genie.");

    } catch (error) {
        showMessage(authMessage, error.message, true);
    }
});

// =========================================
// SIGNUP
// =========================================

signupForm.addEventListener("submit", async event => {
    event.preventDefault();

    const allergensText =
        document.getElementById("signupAllergens").value.trim();

    const allergens = allergensText
        ? allergensText.split(",").map(item => item.trim()).filter(Boolean)
        : [];

    const signupData = {
        name: document.getElementById("signupName").value.trim(),
        email: document.getElementById("signupEmail").value.trim(),
        password: document.getElementById("signupPassword").value,
        city: document.getElementById("signupCity").value.trim(),
        address: document.getElementById("signupAddress").value.trim(),
        diet: document.getElementById("signupDiet").value,
        allergens: allergens,
        budget: Number(document.getElementById("signupBudget").value)
    };

    try {
        authMessage.textContent = "Creating your account...";

        const data = await apiRequest("/signup", {
            method: "POST",
            body: JSON.stringify(signupData)
        });

        if (data.error) {
            throw new Error(data.error);
        }

        if (data.token) {
            localStorage.setItem("authToken", data.token);
            localStorage.setItem("userName", data.name || signupData.name);

            signupForm.reset();
            updateAuthUI();

            alert("Account created successfully!");
        } else {
            showAuth("login");
            document.getElementById("loginEmail").value = signupData.email;
            showMessage(authMessage, "Account created! Please log in.");
        }

    } catch (error) {
        showMessage(authMessage, error.message, true);
    }
});

// =========================================
// CREATE EXTRA WEBSITE SECTIONS
// =========================================

const resultsContainer = document.getElementById("restaurantResults");

const extraSections = document.createElement("div");

extraSections.innerHTML = `
    <section class="results-section" id="dishSection">
        <h2>🍛 Available Food Items</h2>
        <div id="dishResults">
            <p>Select a restaurant to view its dishes.</p>
        </div>
    </section>

    <section class="results-section" id="cartSection">
        <h2>🛒 My Shopping Cart</h2>
        <div id="cartResults">
            <p>Your cart is empty.</p>
        </div>
        <h3 id="cartTotal">Total: ₹0</h3>
        <button type="button" id="checkoutBtn">Place Order</button>
    </section>

    <section class="results-section" id="ordersSection">
        <h2>📦 My Orders</h2>
        <button type="button" id="ordersBtn">View Order History</button>
        <div id="ordersResults"></div>
    </section>
`;

protectedContent.appendChild(extraSections);

// Add navigation links
appNav.insertAdjacentHTML(
    "beforeend",
    `
    <a href="#cartSection">My Cart</a>
    <a href="#ordersSection">My Orders</a>
    `
);

const dishResults = document.getElementById("dishResults");
const cartResults = document.getElementById("cartResults");
const cartTotal = document.getElementById("cartTotal");
const ordersResults = document.getElementById("ordersResults");

// =========================================
// RESTAURANT SEARCH
// =========================================

const searchBtn = document.getElementById("searchBtn");

searchBtn.addEventListener("click", searchRestaurants);

async function searchRestaurants() {
    const city = document.getElementById("city").value.trim();
    const cuisine = document.getElementById("cuisine").value;

    const params = new URLSearchParams();

    if (city) params.append("city", city);
    if (cuisine) params.append("cuisine", cuisine);

    const query = params.toString();

    resultsContainer.innerHTML = "<p>Searching restaurants...</p>";

    try {
        const data = await apiRequest(
            `/search-restaurants${query ? "?" + query : ""}`
        );

        const restaurants = getArray(data);

        if (restaurants.length === 0) {
            resultsContainer.innerHTML =
                "<p>No restaurants found. Try another city or cuisine.</p>";
            return;
        }

        resultsContainer.innerHTML = restaurants.map(restaurant => `
            <div class="restaurant-card">
                <h3>${escapeHTML(restaurant.name)}</h3>
                <p>📍 ${escapeHTML(restaurant.city)}</p>
                <p>🍽️ ${escapeHTML(restaurant.cuisine)}</p>
                <p>⭐ Rating: ${escapeHTML(restaurant.rating ?? "N/A")}</p>
                <p>📌 ${escapeHTML(restaurant.address ?? "")}</p>
                <p>${restaurant.is_open ? "🟢 Open" : "🔴 Closed"}</p>

                <button
                    type="button"
                    class="view-dishes-btn"
                    data-id="${escapeHTML(restaurant.id)}">
                    View Food Items
                </button>
            </div>
        `).join("");

    } catch (error) {
        resultsContainer.innerHTML =
            `<p class="error-message">${escapeHTML(error.message)}</p>`;
    }
}

// =========================================
// DISPLAY RESTAURANT DISHES
// =========================================

resultsContainer.addEventListener("click", event => {
    const button = event.target.closest(".view-dishes-btn");

    if (button) {
        loadDishes(button.dataset.id);
    }
});

async function loadDishes(restaurantId) {
    dishResults.innerHTML = "<p>Loading food items...</p>";

    document.getElementById("dishSection").scrollIntoView({
        behavior: "smooth"
    });

    try {
        const data = await apiRequest(
            `/restaurants/${encodeURIComponent(restaurantId)}/dishes`
        );

        const dishes = getArray(data);

        if (dishes.length === 0) {
            dishResults.innerHTML =
                "<p>No dishes available for this restaurant.</p>";
            return;
        }

        dishResults.innerHTML = dishes.map(dish => `
            <div class="restaurant-card dish-card">
                <h3>${escapeHTML(dish.name)}</h3>
                <p>💰 Price: ₹${escapeHTML(dish.price)}</p>
                <p>🥗 Food type: ${escapeHTML(dish.veg_type)}</p>
                <p>🌶️ Spice level: ${escapeHTML(dish.spice_level)}</p>
                <p>🌿 Jain friendly: ${dish.jain_friendly ? "Yes" : "No"}</p>
                <p>⚠️ Allergens: ${escapeHTML(dish.allergens || "None listed")}</p>

                <label>
                    Quantity:
                    <input
                        type="number"
                        class="dish-quantity"
                        min="1"
                        max="20"
                        value="1"
                        style="width:65px;padding:6px">
                </label>

                <button
                    type="button"
                    class="add-cart-btn"
                    data-id="${escapeHTML(dish.id)}">
                    Add to Cart 🛒
                </button>
            </div>
        `).join("");

    } catch (error) {
        dishResults.innerHTML =
            `<p class="error-message">${escapeHTML(error.message)}</p>`;
    }
}

// =========================================
// ADD FOOD TO CART
// =========================================

dishResults.addEventListener("click", async event => {
    const button = event.target.closest(".add-cart-btn");

    if (!button) return;

    const card = button.closest(".dish-card");
    const quantityInput = card.querySelector(".dish-quantity");
    const quantity = Number(quantityInput.value);

    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 20) {
        alert("Please enter a quantity between 1 and 20.");
        return;
    }

    const dishId = button.dataset.id;

    try {
        button.disabled = true;
        button.textContent = "Adding...";

        await apiRequest("/cart", {
            method: "POST",
            body: JSON.stringify({
                dish_id: dishId,
                quantity: quantity
            })
        });

        alert("Food item added to your cart!");

        await loadCart();

    } catch (error) {
        alert(error.message);
    } finally {
        button.disabled = false;
        button.textContent = "Add to Cart 🛒";
    }
});

// =========================================
// VIEW CART
// =========================================

async function loadCart() {
    if (!localStorage.getItem("authToken")) return;

    cartResults.innerHTML = "<p>Loading cart...</p>";

    try {
        const data = await apiRequest("/cart");
        const items = getArray(data);

        if (items.length === 0) {
            cartResults.innerHTML = "<p>Your cart is empty. Add some food!</p>";
            cartTotal.textContent = "Total: ₹0";
            return;
        }

        let total = 0;

        cartResults.innerHTML = items.map(item => {
            const price = Number(item.price ?? item.dish?.price ?? 0);
            const quantity = Number(item.quantity ?? 1);
            const subtotal = Number(item.subtotal ?? price * quantity);

            total += subtotal;

            const itemId = item.id ?? item.item_id;

            return `
                <div class="restaurant-card cart-card">
                    <h3>${escapeHTML(item.dish_name ?? item.name ?? item.dish?.name ?? item.dish_id)}</h3>
                    <p>Price: ₹${escapeHTML(price)}</p>
                    <p>Quantity: ${escapeHTML(quantity)}</p>
                    <p>Subtotal: ₹${escapeHTML(subtotal)}</p>

                    <label>
                        New quantity:
                        <input
                            type="number"
                            min="1"
                            max="20"
                            value="${escapeHTML(quantity)}"
                            class="cart-quantity"
                            style="width:70px;padding:6px">
                    </label>

                    <button
                        type="button"
                        class="update-cart-btn"
                        data-id="${escapeHTML(itemId)}">
                        Update
                    </button>

                    <button
                        type="button"
                        class="remove-cart-btn"
                        data-id="${escapeHTML(itemId)}">
                        Remove
                    </button>
                </div>
            `;
        }).join("");

        cartTotal.textContent =
            `Total: ₹${Number(data.total_amount ?? data.total ?? total).toFixed(2)}`;

    } catch (error) {
        cartResults.innerHTML =
            `<p class="error-message">${escapeHTML(error.message)}</p>`;
    }
}

// =========================================
// UPDATE AND REMOVE CART ITEMS
// =========================================

cartResults.addEventListener("click", async event => {
    const updateButton = event.target.closest(".update-cart-btn");
    const removeButton = event.target.closest(".remove-cart-btn");

    if (updateButton) {
        const card = updateButton.closest(".cart-card");
        const quantity = Number(card.querySelector(".cart-quantity").value);

        if (!Number.isInteger(quantity) || quantity < 1 || quantity > 20) {
            alert("Enter a quantity between 1 and 20.");
            return;
        }

        try {
            await apiRequest(
                `/cart/${encodeURIComponent(updateButton.dataset.id)}`,
                {
                    method: "PUT",
                    body: JSON.stringify({ quantity })
                }
            );

            alert("Cart updated successfully.");
            await loadCart();

        } catch (error) {
            alert(error.message);
        }
    }

    if (removeButton) {
        if (!confirm("Are you sure you want to remove this food item?")) {
            return;
        }

        try {
            await apiRequest(
                `/cart/${encodeURIComponent(removeButton.dataset.id)}`,
                { method: "DELETE" }
            );

            alert("Item removed from cart.");
            await loadCart();

        } catch (error) {
            alert(error.message);
        }
    }
});

// =========================================
// CHECKOUT
// =========================================

document.getElementById("checkoutBtn").addEventListener(
    "click",
    checkout
);

async function checkout() {
    if (!confirm("Are you sure you want to place your order?")) {
        return;
    }

    const deliveryAddress = prompt(
        "Enter your delivery address:"
    );

    if (!deliveryAddress || !deliveryAddress.trim()) {
        alert("Please enter a delivery address.");
        return;
    }

    try {
        const data = await apiRequest("/checkout", {
            method: "POST",
            body: JSON.stringify({
                delivery_address: deliveryAddress.trim()
            })
        });

        alert(data.message || "Order placed successfully!");

        await loadCart();
        await loadOrders();

    } catch (error) {
        alert(error.message);
    }
}

// =========================================
// ORDER HISTORY
// =========================================

document.getElementById("ordersBtn").addEventListener(
    "click",
    loadOrders
);

async function loadOrders() {
    ordersResults.innerHTML = "<p>Loading your orders...</p>";

    try {
        const data = await apiRequest("/orders");
        const orders = getArray(data);

        if (orders.length === 0) {
            ordersResults.innerHTML = "<p>You haven't placed any orders yet.</p>";
            return;
        }

        ordersResults.innerHTML = orders.map(order => `
            <div class="restaurant-card">
                <h3>Order #${escapeHTML(order.id)}</h3>
                <p>💰 Total: ₹${escapeHTML(order.total_amount)}</p>
                <p>📦 Status: ${escapeHTML(order.status)}</p>
                <p>📍 Delivery: ${escapeHTML(order.delivery_address)}</p>
                <p>🕒 Date: ${escapeHTML(order.created_at)}</p>
            </div>
        `).join("");

    } catch (error) {
        ordersResults.innerHTML =
            `<p class="error-message">${escapeHTML(error.message)}</p>`;
    }
}

// =========================================
// INITIALIZE WEBSITE
// =========================================

document.addEventListener("DOMContentLoaded", () => {
    updateAuthUI();
});
