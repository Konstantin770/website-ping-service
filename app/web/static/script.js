const form = document.getElementById("site-form");
const input = document.getElementById("site-url");
const button = document.getElementById("add-button");
const table = document.getElementById("sites-table");
const error = document.getElementById("error-message");

let busy = false;
let initialized = false;

const statusNames = {
    up: "Доступен",
    down: "Недоступен",
    unknown: "Ожидание"
};

function showMessage(message) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 3;
    cell.textContent = message;

    row.appendChild(cell);
    table.replaceChildren(row);
}

function renderSites(sites) {
    table.replaceChildren();

    if (sites.length === 0) {
        showMessage("Вы ещё не добавили ни одного сайта");
        return;
    }

    for (const site of sites) {
        const row = document.createElement("tr");

        const urlCell = document.createElement("td");
        urlCell.textContent = site.url;

        const statusCell = document.createElement("td");
        const statusBlock = document.createElement("span");
        const dot = document.createElement("span");
        const label = document.createElement("span");

        const status = Object.hasOwn(statusNames, site.status)
            ? site.status
            : "unknown";

        statusBlock.className = "status";
        dot.className = "dot " + status;
        label.textContent = statusNames[status];

        statusBlock.append(dot, label);
        statusCell.appendChild(statusBlock);

        const timeCell = document.createElement("td");

        timeCell.textContent = site.checked_at
            ? new Date(site.checked_at).toLocaleString("ru-RU")
            : "—";

        row.append(urlCell, statusCell, timeCell);
        table.appendChild(row);
    }
}

async function loadSites() {
    try {
        const response = await fetch("/api/sites", {
            cache: "no-store",
            signal: AbortSignal.timeout(4000)
        });

        if (!response.ok) {
            throw new Error("Ошибка получения списка");
        }

        const sites = await response.json();

        renderSites(sites);
        initialized = true;

    } catch (err) {
        showMessage("Не удалось получить актуальные статусы");
    }
}

async function refreshSites() {
    if (busy) {
        return;
    }

    busy = true;
    button.disabled = true;

    try {
        await loadSites();
    } finally {
        busy = false;
        button.disabled = !initialized;
    }
}

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    if (busy || !initialized) {
        return;
    }

    const url = input.value.trim();

    if (!url) {
        error.textContent = "Введите адрес сайта";
        return;
    }

    busy = true;
    button.disabled = true;
    error.textContent = "";

    try {
        const response = await fetch("/api/sites", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url }),
            signal: AbortSignal.timeout(4000)
        });

        const data = await response.json();

        if (!response.ok) {
            error.textContent = typeof data.detail === "string"
                ? data.detail
                : "Некорректный адрес сайта";
            return;
        }

        input.value = "";

        await loadSites();

    } catch (err) {
        error.textContent = "Ошибка соединения с сервером";

    } finally {
        busy = false;
        button.disabled = false;
    }
});

refreshSites();

setInterval(refreshSites, 5000);
