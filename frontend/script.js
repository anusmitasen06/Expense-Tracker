const expenseForm = document.getElementById("expense-form");
const expenseTableBody = document.getElementById("expense-table-body");

const totalExpensesElement = document.getElementById("total-expenses");
const expenseCountElement = document.getElementById("expense-count");

let expenses = [];
const API_URL = "http://127.0.0.1:8000/expenses/";

expenseForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const title = document.getElementById("title").value;
    const amount = parseFloat(document.getElementById("amount").value);
    const category = document.getElementById("category").value;
    const date = document.getElementById("date").value;
    const description = document.getElementById("description").value;

    const expense = {
        title,
        amount,
        category,
        date,
        description
    };

    fetch(API_URL, {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify(expense)
})
.then(response => {
    if (!response.ok) {
        throw new Error("Failed to add expense");
    }
    return response.json();
})
.then(data => {
    loadExpenses();
    expenseForm.reset();
})
.catch(error => {
    console.error("Error:", error);
    alert("Could not add expense. Check the backend.");
});
});

function displayExpenses() {
    expenseTableBody.innerHTML = "";

    expenses.forEach(function (expense, index) {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${expense.title}</td>
            <td>₹${expense.amount.toFixed(2)}</td>
            <td>${expense.category}</td>
            <td>${expense.date}</td>
            <td>${expense.description}</td>
            <td>
                <button onclick="deleteExpense(${index})">Delete</button>
            </td>
        `;

        expenseTableBody.appendChild(row);
    });
}

function updateSummary() {
    const total = expenses.reduce(function (sum, expense) {
        return sum + expense.amount;
    }, 0);

    totalExpensesElement.textContent = "₹" + total.toFixed(2);
    expenseCountElement.textContent = expenses.length;
}


function deleteExpense(index) {
    const expense = expenses[index];

    fetch(`${API_URL}${expense.id}`, {
        method: "DELETE"
    })
    .then(response => {
        if (!response.ok) {
            throw new Error("Failed to delete expense");
        }

        loadExpenses();
    })
    .catch(error => {
        console.error("Error deleting expense:", error);
        alert("Could not delete expense.");
    });
}

function loadExpenses() {
    fetch(API_URL)
        .then(response => response.json())
        .then(data => {
            expenses = data;
            displayExpenses();
            updateSummary();
        })
        .catch(error => {
            console.error("Error loading expenses:", error);
        });
}

loadExpenses();
function loadSummary() {
    fetch("http://127.0.0.1:8000/summary")
        .then(response => response.json())
        .then(data => {
            totalExpensesElement.textContent =
                "₹" + data.total_expenses.toFixed(2);
        })
        .catch(error => {
            console.error("Error loading summary:", error);
        });
}

loadSummary();
function loadCategorySummary() {
    fetch("http://127.0.0.1:8000/summary/categories")
        .then(response => response.json())
        .then(data => {
            const categoryTableBody =
                document.getElementById("category-table-body");

            categoryTableBody.innerHTML = "";

            data.category_expenses.forEach(item => {
                const row = document.createElement("tr");

                row.innerHTML = `
                    <td>${item.category}</td>
                    <td>₹${item.total.toFixed(2)}</td>
                `;

                categoryTableBody.appendChild(row);
            });
        })
        .catch(error => {
            console.error("Error loading category summary:", error);
        });
}

loadCategorySummary();
