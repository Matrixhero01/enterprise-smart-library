document.addEventListener("DOMContentLoaded", () => {
    const API = "/api";

    const $ = (id) => document.getElementById(id);

    const toast = (message, type = "success") => {
        const element = $("toast");
        element.textContent = message;
        element.className = `toast show ${type}`;

        setTimeout(() => {
            element.className = "toast";
        }, 3000);
    };

    const escapeValue = (value) => String(value ?? "");

    async function apiRequest(endpoint, options = {}) {
        const csrfToken = document.querySelector(
            'meta[name="csrf-token"]'
        )?.getAttribute("content");

        const response = await fetch(`${API}${endpoint}`, {
            ...options,
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                ...(csrfToken ? { "X-CSRFToken": csrfToken } : {}),
                ...options.headers
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || data.message || "Request failed");
        }

        return data;
    }

    function createCell(value) {
        const cell = document.createElement("td");
        cell.textContent = escapeValue(value);
        return cell;
    }

    function createActionButton(label, className, callback) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = label;
        button.className = className;
        button.addEventListener("click", callback);
        return button;
    }

    function openModal(id) {
        const modal = $(id);
        if (modal) modal.classList.add("active");
    }

    function closeModal(id) {
        const modal = $(id);
        if (modal) modal.classList.remove("active");
    }

    async function loadBooks() {
        const result = await apiRequest("/books");
        const books = result.books || [];
        const table = $("booksTable");

        if (!table) return;

        table.replaceChildren();

        books.forEach((book) => {
            const row = document.createElement("tr");

            row.append(
                createCell(book.book_id),
                createCell(book.title),
                createCell(book.author),
                createCell(book.isbn),
                createCell(book.total_copies),
                createCell(book.available_copies)
            );

            table.appendChild(row);
        });

        if ($("totalBooks")) $("totalBooks").textContent = books.length;
        if ($("totalCopies")) {
            $("totalCopies").textContent = books.reduce(
                (sum, book) => sum + Number(book.total_copies || 0), 0
            );
        }
        if ($("availableCopies")) {
            $("availableCopies").textContent = books.reduce(
                (sum, book) => sum + Number(book.available_copies || 0), 0
            );
        }

        updateBookDropdowns(books);
    }

    async function loadUsers() {
        const result = await apiRequest("/users");
        const users = result.users || [];
        const table = $("usersTable");

        if (!table) return;

        table.replaceChildren();

        users.forEach((user) => {
            const row = document.createElement("tr");

            row.append(
                createCell(user.user_id),
                createCell(user.name),
                createCell(user.email),
                createCell(user.role),
                createCell(user.active_loans)
            );

            table.appendChild(row);
        });

        if ($("totalUsers")) $("totalUsers").textContent = users.length;

        updateUserDropdowns(users);
    }

    function updateBookDropdowns(books) {
        ["borrowBook", "returnBook"].forEach((id) => {
            const select = $(id);
            if (!select) return;

            const previousValue = select.value;
            select.replaceChildren();

            const placeholder = document.createElement("option");
            placeholder.value = "";
            placeholder.textContent = "Select a book";
            select.appendChild(placeholder);

            books.forEach((book) => {
                const option = document.createElement("option");
                option.value = book.book_id;
                option.textContent = `${book.book_id} - ${book.title}`;
                select.appendChild(option);
            });

            select.value = previousValue;
        });
    }

    function updateUserDropdowns(users) {
        ["borrowUser", "returnUser"].forEach((id) => {
            const select = $(id);
            if (!select) return;

            const previousValue = select.value;
            select.replaceChildren();

            const placeholder = document.createElement("option");
            placeholder.value = "";
            placeholder.textContent = "Select a user";
            select.appendChild(placeholder);

            users.forEach((user) => {
                const option = document.createElement("option");
                option.value = user.user_id;
                option.textContent = `${user.user_id} - ${user.name}`;
                select.appendChild(option);
            });

            select.value = previousValue;
        });
    }

    async function refreshDashboard() {
        try {
            await Promise.all([loadBooks(), loadUsers()]);
        } catch (error) {
            console.error(error);
            toast(error.message, "error");
        }
    }

    const addBookForm = $("addBookForm");

    if (addBookForm) {
        addBookForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const book = {
                book_id: $("newBookId").value.trim(),
                title: $("newBookTitle").value.trim(),
                author: $("newBookAuthor").value.trim(),
                isbn: $("newBookIsbn").value.trim(),
                total_copies: Number($("newBookCopies").value)
            };

            try {
                await apiRequest("/books", {
                    method: "POST",
                    body: JSON.stringify(book)
                });

                addBookForm.reset();
                closeModal("bookModal");
                toast("Book added successfully!");
                await refreshDashboard();
            } catch (error) {
                toast(error.message, "error");
            }
        });
    }

    const addUserForm = $("addUserForm");

    if (addUserForm) {
        addUserForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const user = {
                user_id: $("newUserId").value.trim(),
                name: $("newUserName").value.trim(),
                email: $("newUserEmail").value.trim(),
                role: $("newUserRole").value
            };

            try {
                await apiRequest("/users", {
                    method: "POST",
                    body: JSON.stringify(user)
                });

                addUserForm.reset();
                closeModal("userModal");
                toast("User registered successfully!");
                await refreshDashboard();
            } catch (error) {
                toast(error.message, "error");
            }
        });
    }

    const borrowForm = $("borrowForm");

    if (borrowForm) {
        borrowForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            try {
                await apiRequest("/borrow", {
                    method: "POST",
                    body: JSON.stringify({
                        user_id: $("borrowUser").value,
                        book_id: $("borrowBook").value
                    })
                });

                borrowForm.reset();
                toast("Book checked out successfully!");
                await refreshDashboard();
            } catch (error) {
                toast(error.message, "error");
            }
        });
    }

    const returnForm = $("returnForm");

    if (returnForm) {
        returnForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            try {
                await apiRequest("/return", {
                    method: "POST",
                    body: JSON.stringify({
                        user_id: $("returnUser").value,
                        book_id: $("returnBook").value
                    })
                });

                returnForm.reset();
                toast("Book returned successfully!");
                await refreshDashboard();
            } catch (error) {
                toast(error.message, "error");
            }
        });
    }

    const searchInput = $("bookSearch");

    if (searchInput) {
        searchInput.addEventListener("input", () => {
            const query = searchInput.value.toLowerCase();

            document.querySelectorAll("#booksTable tr").forEach((row) => {
                row.hidden = !row.textContent.toLowerCase().includes(query);
            });
        });
    }

    document.querySelectorAll("[data-modal-open]").forEach((button) => {
        button.addEventListener("click", () => {
            openModal(button.dataset.modalOpen);
        });
    });

    document.querySelectorAll("[data-modal-close]").forEach((button) => {
        button.addEventListener("click", () => {
            closeModal(button.dataset.modalClose);
        });
    });

    document.querySelectorAll(".modal").forEach((modal) => {
        modal.addEventListener("click", (event) => {
            if (event.target === modal) {
                modal.classList.remove("active");
            }
        });
    });

    refreshDashboard();
});
