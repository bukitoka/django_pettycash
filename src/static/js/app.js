// htmx glue: popup forms, alerts, receipts, report tables and live notifications.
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

  document.body.addEventListener("htmx:afterSettle", setUpTables);

  document.body.addEventListener("htmx:responseError", () => {
    Swal.fire("Oopss!", "Something went wrong. Please try again.", "error");
  });

  document.body.addEventListener("crud:saved", (event) => {
    modal().hide();
    Swal.fire("Success", event.detail.message, "success");
  });

  document.addEventListener("click", (event) => {
    const remove = event.target.closest("[data-delete-url]");
    if (remove) {
      Swal.fire({
        title: "Are you sure?",
        text: "You won't be able to revert this!",
        icon: "warning",
        showCancelButton: true,
        confirmButtonText: "Yes, delete it!",
      }).then((result) => {
        if (result.isConfirmed) htmx.ajax("POST", remove.dataset.deleteUrl, { swap: "none" });
      });
    }

    const receipt = event.target.closest("[data-receipt]");
    if (receipt) {
      Swal.fire({
        imageUrl: receipt.dataset.receipt,
        imageAlt: "receipt",
        width: "40rem",
        padding: "2rem",
        showConfirmButton: false,
        showCloseButton: true,
      });
    }
  });

  document.addEventListener("change", (event) => {
    if (event.target.matches("[data-autosubmit]")) event.target.form.submit();
    if (event.target.matches(".custom-file input[type=file]")) {
      const label = event.target.parentElement.querySelector(".custom-file-label");
      label.textContent = event.target.files[0]?.name ?? "Choose file";
    }
  });

  // Thousands separators while typing amounts: 1500000 -> 1.500.000
  document.addEventListener("input", (event) => {
    if (event.target.matches("[data-rupiah]")) {
      const negative = event.target.value.trim().startsWith("-") ? "-" : "";
      const digits = event.target.value.replace(/\D/g, "");
      event.target.value = negative + digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    }
    if (event.target.matches("[data-table-search]")) {
      const table = document.getElementById(event.target.dataset.tableSearch);
      showPage(table, 1, event.target.value);
    }
  });

  // Search and paging for tables that are rendered in full (reports).
  function showPage(table, page, term = table.dataset.term || "") {
    const rows = [...table.tBodies[0].rows].filter((row) => !row.hasAttribute("data-empty"));
    const needle = term.trim().toLowerCase();
    const matches = rows.filter((row) => row.textContent.toLowerCase().includes(needle));
    const size = Number(table.dataset.paginate);
    const pages = Math.max(1, Math.ceil(matches.length / size));
    const current = Math.min(Math.max(page, 1), pages);
    const start = (current - 1) * size;

    table.dataset.term = term;
    rows.forEach((row) => row.classList.add("d-none"));
    matches.slice(start, start + size).forEach((row) => row.classList.remove("d-none"));

    const pager = document.querySelector(`[data-pager="${table.id}"]`);
    pager.classList.toggle("d-none", rows.length === 0);
    pager.querySelector("[data-pager-info]").textContent =
      `Showing ${matches.length ? start + 1 : 0} to ${Math.min(start + size, matches.length)} ` +
      `of ${matches.length} entries`;

    const link = (label, target, { active = false, disabled = false } = {}) => {
      const item = document.createElement("li");
      item.className = `page-item${active ? " active" : ""}${disabled ? " disabled" : ""}`;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "page-link";
      button.textContent = label;
      button.addEventListener("click", () => showPage(table, target));
      item.append(button);
      return item;
    };
    const numbers = [];
    for (let n = Math.max(1, current - 2); n <= Math.min(pages, current + 2); n++) {
      numbers.push(link(n, n, { active: n === current }));
    }
    pager.querySelector(".pagination").replaceChildren(
      link("First", 1, { disabled: current === 1 }),
      link("Previous", current - 1, { disabled: current === 1 }),
      ...numbers,
      link("Next", current + 1, { disabled: current === pages }),
      link("Last", pages, { disabled: current === pages }),
    );
  }

  function setUpTables() {
    document.querySelectorAll("table[data-paginate]").forEach((table) => {
      if (!table.dataset.term) showPage(table, 1);
    });
  }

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
        row.className = "card p-3 mb-2 rounded border-0 text-purple bg-purple-low";
        const title = document.createElement("h6");
        title.className = "mb-1";
        title.textContent = item.message;
        const detail = document.createElement("div");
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
    });
    socket.addEventListener("close", () => {
      setTimeout(() => connect(Math.min(delay * 2, 30000)), delay);
    });
  }

  setUpTables();
  markRead();
  renderNotifications();
  connect();
})();
