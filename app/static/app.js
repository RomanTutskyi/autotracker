
const $ = id => document.getElementById(id);
const API_BASE = window.location.pathname.startsWith("/autotracker/")
    ? "/autotracker"
    : "";

let apiKey = "";
let currentPage = "dashboard";
let cars = [];
let editingRecord = null;
let editingResource = null;

const titles = {
    dashboard: "Панель керування",
    cars: "Мої автомобілі",
    fuel: "Заправки",
    maintenance: "Технічне обслуговування",
    reminders: "Нагадування про ТО",
    currency: "Конвертер валют"
};

const number = value =>
    Number(value).toLocaleString("uk-UA", {
        maximumFractionDigits: 2
    });

const money = value => `${number(value)} ₴`;

const today = () => {
    const date = new Date();
    const offset = date.getTimezoneOffset() * 60000;
    return new Date(date.getTime() - offset)
        .toISOString().slice(0, 10);
};

function notify(message, type = "success") {
    const element = $("notification");
    element.textContent = message;
    element.className = type;
    element.hidden = false;
}

function createElement(tag, text, className) {
    const element = document.createElement(tag);

    if (text !== undefined) {
        element.textContent = text;
    }

    if (className) {
        element.className = className;
    }

    return element;
}

async function api(path, options = {}) {
    const headers = {
        "X-API-Key": apiKey,
        ...options.headers
    };

    if (options.body) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers
    });

    if (!response.ok) {
        let message = `HTTP ${response.status}`;

        if (response.status === 401) {
            message = "Неправильний або відсутній API-ключ.";
        } else if (response.status === 429) {
            message = "Перевищено ліміт запитів. Повторіть через "
                + (response.headers.get("Retry-After") || 60)
                + " секунд.";
        } else {
            const data = await response.json().catch(() => null);

            if (data?.detail) {
                message = typeof data.detail === "string"
                    ? data.detail
                    : JSON.stringify(data.detail);
            }
        }

        throw new Error(message);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}

async function loadVersion() {
    try {
        const response = await fetch(`${API_BASE}/version`);
        if (!response.ok) throw new Error();

        const data = await response.json();

        $("app-version").textContent =
            `AutoTracker v${data.version}`;
    } catch {
        $("app-version").textContent = "AutoTracker";
    }
}

function clearData() {
    cars = [];

    [
        "total-expenses",
        "fuel-consumption",
        "current-mileage",
        "cars-count",
        "fuel-expenses",
        "maintenance-expenses"
    ].forEach(id => {
        $(id).textContent = "—";
    });

    [
        "cars-list",
        "fuel-list",
        "maintenance-list",
        "reminders-list",
        "dashboard-reminders",
        "currency-rates",
        "currency-result"
    ].forEach(id => {
        $(id).replaceChildren();
    });

    $("fuel-bar").style.width = "0%";
    $("maintenance-bar").style.width = "0%";

    $("dashboard-car").replaceChildren(
        new Option("Усі автомобілі", "")
    );
}

async function loadCars() {
    cars = await api("/cars");

    const select = $("dashboard-car");
    const previousValue = select.value;

    select.replaceChildren(
        new Option("Усі автомобілі", "")
    );

    cars.forEach(car => {
        select.append(
            new Option(
                `${car.brand} ${car.model} (${car.year})`,
                car.id
            )
        );
    });

    if ([...select.options].some(
        option => option.value === previousValue
    )) {
        select.value = previousValue;
    }
}

function carName(id) {
    const car = cars.find(item => item.id === id);

    return car
        ? `${car.brand} ${car.model}`
        : `Автомобіль №${id}`;
}

function renderReminders(container, data) {
    container.replaceChildren();

    if (!data.length) {
        container.append(
            createElement("p", "Нагадувань немає.", "muted")
        );
        return;
    }

    const statusNames = {
        overdue: "Термін настав або прострочено",
        due_soon: "Скоро потрібно ТО",
        upcoming: "Заплановано"
    };

    data.forEach(item => {
        const record = createElement("div", undefined, "record");

        record.append(
            createElement("h3", item.service_type),
            createElement("p", `${item.brand} ${item.model}`),
            createElement(
                "strong",
                statusNames[item.status],
                `status-${item.status}`
            )
        );

        if (item.days_remaining !== null) {
            record.append(
                createElement(
                    "p",
                    `Залишок часу: ${item.days_remaining} днів`
                )
            );
        }

        if (item.kilometers_remaining !== null) {
            record.append(
                createElement(
                    "p",
                    `Залишок пробігу: ${number(item.kilometers_remaining)} км`
                )
            );
        }

        container.append(record);
    });
}

async function loadDashboard() {
    const id = $("dashboard-car").value;
    const query = id ? `?car_id=${id}` : "";

    const [expenses, consumption, mileage, reminders] =
        await Promise.all([
            api(`/statistics/expenses${query}`),
            api(`/statistics/consumption${query}`),
            api(`/statistics/mileage${query}`),
            api(`/reminders${query}`)
        ]);

    $("total-expenses").textContent =
        money(expenses.total_expenses);

    $("fuel-consumption").textContent =
        consumption.average_consumption === null
            ? "Немає даних"
            : `${number(consumption.average_consumption)} л/100 км`;

    const totalMileage = mileage.cars.reduce(
        (sum, car) => sum + car.current_mileage, 0
    );

    $("current-mileage").textContent =
        `${number(totalMileage)} км`;

    $("cars-count").textContent = id ? "1" : cars.length;

    $("fuel-expenses").textContent =
        money(expenses.fuel_expenses);

    $("maintenance-expenses").textContent =
        money(expenses.maintenance_expenses);

    const total = expenses.total_expenses || 1;

    $("fuel-bar").style.width =
        `${expenses.fuel_expenses / total * 100}%`;

    $("maintenance-bar").style.width =
        `${expenses.maintenance_expenses / total * 100}%`;

    renderReminders(
        $("dashboard-reminders"),
        reminders.reminders
    );
}

function recordActions(resource, item) {
    const actions = createElement("div", undefined, "actions");

    const edit = createElement("button", "Редагувати", "secondary");
    edit.addEventListener("click", () => {
        openRecordForm(resource, item);
    });

    const remove = createElement("button", "Видалити", "danger");
    remove.addEventListener("click", async () => {
        const message = resource === "cars"
            ? "Видалити автомобіль разом з усіма його записами?"
            : "Видалити цей запис?";

        if (!confirm(message)) return;

        remove.disabled = true;

        try {
            await api(`/${resource}/${item.id}`, {
                method: "DELETE"
            });

            notify("Запис успішно видалено.");

            await loadCurrentPage();
        } catch (error) {
            notify(error.message, "error");
        } finally {
            remove.disabled = false;
        }
    });

    actions.append(edit, remove);
    return actions;
}

function renderRecords(resource, records) {
    const container = $(`${resource}-list`);
    container.replaceChildren();

    if (!records.length) {
        container.append(
            createElement("p", "Записів поки немає.", "muted")
        );
        return;
    }

    records.forEach(item => {
        const record = createElement("div", undefined, "record");

        let heading;
        let lines;

        if (resource === "cars") {
            heading = `${item.brand} ${item.model}`;

            lines = [
                `Рік випуску: ${item.year}`,
                `Номерний знак: ${item.license_plate}`,
                `Пробіг: ${number(item.mileage)} км`
            ];
        } else if (resource === "fuel") {
            heading = `${carName(item.car_id)} — ${item.date}`;

            lines = [
                `Пальне: ${number(item.liters)} л`,
                `Ціна: ${money(item.price_per_liter)}/л`,
                `Вартість: ${money(item.liters * item.price_per_liter)}`,
                `Пробіг: ${number(item.mileage)} км`,
                item.full_tank ? "Повний бак" : "Часткова заправка"
            ];
        } else {
            heading = item.service_type;

            lines = [
                carName(item.car_id),
                `Дата: ${item.date}`,
                `Вартість: ${money(item.cost)}`,
                `Пробіг: ${number(item.mileage)} км`,
                `Опис: ${item.description || "—"}`,
                `Наступне ТО: ${item.next_service_date || "—"}`,
                `Наступний пробіг: ${item.next_service_mileage ?? "—"}`
            ];
        }

        record.append(createElement("h3", heading));

        lines.forEach(line => {
            record.append(createElement("p", line));
        });

        record.append(recordActions(resource, item));
        container.append(record);
    });
}

async function loadRates() {
    const data = await api("/currency/rates");

    $("currency-rates").replaceChildren();

    Object.values(data.rates).forEach(rate => {
        const card = createElement("div", undefined, "rate-card");

        card.append(
            createElement("h3", rate.currency),
            createElement("p", rate.name),
            createElement("h2", `${rate.rate} ₴`),
            createElement("small", `Дата курсу: ${rate.date}`)
        );

        $("currency-rates").append(card);
    });
}

async function loadCurrentPage() {
    if (!apiKey) {
        notify("Спочатку підключіть API.", "error");
        return;
    }

    try {
        await loadCars();

        switch (currentPage) {
            case "dashboard":
                await loadDashboard();
                break;

            case "cars":
                renderRecords("cars", cars);
                break;

            case "fuel":
                renderRecords("fuel", await api("/fuel"));
                break;

            case "maintenance":
                renderRecords("maintenance", await api("/maintenance"));
                break;

            case "reminders":
                const data = await api("/reminders");
                renderReminders($("reminders-list"), data.reminders);
                break;

            case "currency":
                await loadRates();
                break;
        }
    } catch (error) {
        notify(error.message, "error");
    }
}

const fieldDefinitions = {
    cars: [
        ["brand", "Марка", "text", true],
        ["model", "Модель", "text", true],
        ["year", "Рік випуску", "number", true, 1886],
        ["license_plate", "Номерний знак", "text", true],
        ["mileage", "Пробіг", "number", true, 0]
    ],

    fuel: [
        ["car_id", "Автомобіль", "car", true],
        ["date", "Дата заправки", "date", true],
        ["liters", "Кількість літрів", "number", true, 0.01, 0.01],
        ["price_per_liter", "Ціна за літр", "number", true, 0.01, 0.01],
        ["mileage", "Пробіг", "number", true, 0],
        ["full_tank", "Повний бак", "checkbox", false]
    ],

    maintenance: [
        ["car_id", "Автомобіль", "car", true],
        ["date", "Дата обслуговування", "date", true],
        ["service_type", "Тип обслуговування", "text", true],
        ["description", "Опис робіт", "textarea", false],
        ["cost", "Вартість", "number", true, 0, 0.01],
        ["mileage", "Пробіг", "number", true, 0],
        ["next_service_date", "Дата наступного ТО", "date", false],
        ["next_service_mileage", "Пробіг наступного ТО", "number", false, 0]
    ]
};

function openRecordForm(resource, item = null) {
    if (!apiKey) {
        $("auth-dialog").showModal();
        return;
    }

    if (resource !== "cars" && cars.length === 0) {
        notify("Спочатку додайте автомобіль.", "error");
        return;
    }

    editingResource = resource;
    editingRecord = item;

    $("record-title").textContent =
        item ? "Редагування запису" : "Новий запис";

    const container = $("record-fields");
    container.replaceChildren();

    fieldDefinitions[resource].forEach(definition => {
        const [name, label, type, required, min, step] = definition;
        const fieldId = `field-${name}`;

        let input;

        if (type === "car") {
            input = document.createElement("select");

            cars.forEach(car => {
                input.append(
                    new Option(carName(car.id), car.id)
                );
            });
        } else if (type === "textarea") {
            input = document.createElement("textarea");
        } else {
            input = document.createElement("input");
            input.type = type;
        }

        input.id = fieldId;
        input.name = name;
        input.required = required;

        if (min !== undefined) input.min = min;
        if (step !== undefined) input.step = step;

        if (name === "year") {
            input.max = new Date().getFullYear() + 1;
        }

        const textLabel = createElement("label", label);
        textLabel.htmlFor = fieldId;

        if (type === "checkbox") {
            input.checked = item ? item[name] : true;

            const wrapper = createElement(
                "div", undefined, "checkbox-row"
            );

            wrapper.append(input, textLabel);
            container.append(wrapper);
            return;
        }

        if (item && item[name] !== null) {
            input.value = item[name];
        } else if (name === "date") {
            input.value = today();
        } else if (name === "mileage") {
            input.value = resource === "cars"
                ? 0
                : cars[0].mileage;
        }

        container.append(textLabel, input);
    });

    $("record-dialog").showModal();
}

$("record-form").addEventListener("submit", async event => {
    event.preventDefault();

    const data = {};

    fieldDefinitions[editingResource].forEach(definition => {
        const [name, , type, required] = definition;
        const input = $(`field-${name}`);

        if (type === "checkbox") {
            data[name] = input.checked;
        } else if (!required && input.value === "") {
            data[name] = null;
        } else if (type === "number" || type === "car") {
            data[name] = Number(input.value);
        } else {
            data[name] = input.value.trim();
        }
    });

    const path = editingRecord
        ? `/${editingResource}/${editingRecord.id}`
        : `/${editingResource}`;

    const submit = event.target.querySelector('[type="submit"]');
    submit.disabled = true;

    try {
        await api(path, {
            method: editingRecord ? "PUT" : "POST",
            body: JSON.stringify(data)
        });

        $("record-dialog").close();

        notify("Запис успішно збережено.");

        await loadCurrentPage();
    } catch (error) {
        notify(error.message, "error");
        alert(error.message);
    } finally {
        submit.disabled = false;
    }
});

$("auth-button").addEventListener("click", () => {
    if (apiKey) {
        apiKey = "";
        clearData();

        $("auth-button").textContent = "Підключити API";

        notify("З'єднання з API завершено.");
    } else {
        $("api-key").value = "";
        $("auth-dialog").showModal();
    }
});

$("auth-form").addEventListener("submit", async event => {
    event.preventDefault();

    apiKey = $("api-key").value.trim();

    try {
        await api("/auth/check");

        $("api-key").value = "";
        $("auth-dialog").close();

        $("auth-button").textContent = "Відключити API";

        notify("API успішно підключено.");

        await loadCurrentPage();
    } catch (error) {
        apiKey = "";
        clearData();
        notify(error.message, "error");
        alert(error.message);
    }
});

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        currentPage = button.dataset.page;

        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.toggle("active", item === button);
        });

        document.querySelectorAll(".page").forEach(page => {
            page.classList.toggle("active", page.id === currentPage);
        });

        $("page-title").textContent = titles[currentPage];

        loadCurrentPage();
    });
});

document.querySelectorAll("[data-add]").forEach(button => {
    button.addEventListener("click", () => {
        openRecordForm(button.dataset.add);
    });
});

document.querySelectorAll("[data-close]").forEach(button => {
    button.addEventListener("click", () => {
        $(button.dataset.close).close();
    });
});

$("refresh-button").addEventListener("click", loadCurrentPage);

$("dashboard-car").addEventListener("change", async () => {
    if (!apiKey) return;

    try {
        await loadDashboard();
    } catch (error) {
        notify(error.message, "error");
    }
});

$("currency-form").addEventListener("submit", async event => {
    event.preventDefault();

    if (!apiKey) {
        $("auth-dialog").showModal();
        return;
    }

    try {
        const amount = $("amount").value;
        const currency = $("currency-code").value;

        const data = await api(
            `/currency/convert?amount=${encodeURIComponent(amount)}`
            + `&currency=${encodeURIComponent(currency)}`
        );

        $("currency-result").textContent =
            `${money(data.original_amount)} = `
            + `${number(data.converted_amount)} ${data.target_currency}`;
    } catch (error) {
        notify(error.message, "error");
    }
});

clearData();
loadVersion();
