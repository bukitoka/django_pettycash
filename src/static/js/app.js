// htmx glue: modal forms, toasts, rupiah inputs and live notifications.
(() => {
  const modalElement = document.getElementById("modal");
  const modal = () => bootstrap.Modal.getOrCreateInstance(modalElement);

  document.body.addEventListener("htmx:beforeSwap", (event) => {
    // An expired session redirects to the login page; reload instead of swapping it in.
    if (event.detail.xhr.responseURL.includes("/accounts/login/")) {
      event.detail.shouldSwap = false;
      location.reload();
    }
  });

  document.body.addEventListener("htmx:afterSwap", (event) => {
    if (event.detail.target.id === "modal-content") modal().show();
  });

  document.body.addEventListener("htmx:responseError", () => {
    showToast("Something went wrong. Please try again.", "danger");
  });

  document.body.addEventListener("crud:saved", (event) => {
    modal().hide();
    showToast(event.detail.message, "success");
  });

  function showToast(title, variant = "primary", body = "") {
    const toast = document.createElement("div");
    toast.className = `toast text-bg-${variant} border-0`;
    toast.setAttribute("role", "status");
    const content = document.createElement("div");
    content.className = "toast-body";
    const strong = document.createElement("strong");
    strong.textContent = title;
    content.append(strong);
    if (body) {
      const detail = document.createElement("div");
      detail.textContent = body;
      content.append(detail);
    }
    toast.append(content);
    document.getElementById("toasts").append(toast);
    toast.addEventListener("hidden.bs.toast", () => toast.remove());
    bootstrap.Toast.getOrCreateInstance(toast, { delay: 3500 }).show();
  }

  document.addEventListener("change", (event) => {
    if (event.target.matches("[data-autosubmit]")) event.target.form.submit();
  });

  // Thousands separators while typing amounts: 1500000 -> 1.500.000
  document.addEventListener("input", (event) => {
    if (!event.target.matches("[data-rupiah]")) return;
    const negative = event.target.value.trim().startsWith("-") ? "-" : "";
    const digits = event.target.value.replace(/\D/g, "");
    event.target.value = negative + digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  });

  // Notifications are kept for this browser tab only.
  const STORE = "notifications";
  const read = () => JSON.parse(sessionStorage.getItem(STORE) || "[]");

  function renderNotifications() {
    const items = read();
    const unread = items.filter((item) => item.unread).length;
    for (const badge of document.querySelectorAll("[data-notification-badge]")) {
      badge.textContent = unread;
      badge.classList.toggle("d-none", unread === 0);
    }
    const list = document.getElementById("notification-list");
    if (!list || items.length === 0) return;
    list.replaceChildren(
      ...items.map((item) => {
        const row = document.createElement("li");
        row.className = "list-group-item";
        const title = document.createElement("div");
        title.className = "fw-semibold";
        title.textContent = item.message;
        const detail = document.createElement("div");
        detail.className = "small text-body-secondary";
        detail.textContent = `${item.detail} (${item.time})`;
        row.append(title, detail);
        return row;
      }),
    );
  }

  function markRead() {
    if (!document.getElementById("notification-list")) return;
    sessionStorage.setItem(
      STORE,
      JSON.stringify(read().map((item) => ({ ...item, unread: false }))),
    );
  }

  function connect(delay = 1000) {
    const scheme = location.protocol === "https:" ? "wss" : "ws";
    const socket = new WebSocket(`${scheme}://${location.host}/notifications/`);
    socket.addEventListener("open", () => (delay = 1000));
    socket.addEventListener("message", (event) => {
      const data = JSON.parse(event.data);
      const item = { ...data, unread: true, time: new Date().toLocaleTimeString() };
      sessionStorage.setItem(STORE, JSON.stringify([item, ...read()].slice(0, 50)));
      markRead();
      renderNotifications();
      showToast(data.message, "primary", data.detail);
    });
    socket.addEventListener("close", () => {
      setTimeout(() => connect(Math.min(delay * 2, 30000)), delay);
    });
  }

  markRead();
  renderNotifications();
  connect();
})();
