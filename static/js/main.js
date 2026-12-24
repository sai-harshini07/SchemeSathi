// SchemeSathi interactive client helpers

document.addEventListener("DOMContentLoaded", () => {
  // 1. Auto-dismiss flash alerts gently after 6 seconds
  document.querySelectorAll(".alert.auto-dismiss").forEach((alertEl) => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
      if (bsAlert) bsAlert.close();
    }, 6000);
  });

  // 2. Document checklist interactive toggle (DB-backed for logged-in users, localStorage for guests)
  const checklistContainer = document.querySelector("[data-doc-checklist]");
  if (checklistContainer) {
    const schemeCode = checklistContainer.dataset.schemeCode;
    const schemeId = checklistContainer.dataset.schemeId;
    const isLoggedIn = checklistContainer.dataset.loggedIn === "true";
    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";
    const storageKey = `schemesathi_docs_${schemeCode}`;

    const updateProgress = () => {
      const checkboxes = checklistContainer.querySelectorAll(".doc-checkbox");
      const checked = checklistContainer.querySelectorAll(".doc-checkbox:checked").length;
      const total = checkboxes.length;
      const bar = document.getElementById("docProgressBar");
      const label = document.getElementById("docProgressLabel");
      if (bar && total > 0) {
        const pct = Math.round((checked / total) * 100);
        bar.style.width = `${pct}%`;
        bar.setAttribute("aria-valuenow", pct);
      }
      if (label) {
        label.textContent = `${checked} / ${total}`;
      }
    };

    if (!isLoggedIn) {
      let saved = {};
      try {
        saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
      } catch (_err) {
        saved = {};
      }
      checklistContainer.querySelectorAll(".doc-checkbox").forEach((cb) => {
        if (saved[cb.dataset.docId]) {
          cb.checked = true;
          cb.closest(".doc-item")?.classList.add("prepared");
        }
      });
    }
    updateProgress();

    checklistContainer.querySelectorAll(".doc-checkbox").forEach((cb) => {
      cb.addEventListener("change", async () => {
        const docId = cb.dataset.docId;
        const row = cb.closest(".doc-item");
        row?.classList.toggle("prepared", cb.checked);
        updateProgress();

        if (isLoggedIn) {
          try {
            const resp = await fetch(`/schemes/${schemeId}/documents/${docId}/toggle`, {
              method: "POST",
              headers: {
                "X-CSRFToken": csrfToken,
                "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/json",
              },
              body: JSON.stringify({}),
            });
            if (!resp.ok) {
              cb.checked = !cb.checked;
              row?.classList.toggle("prepared", cb.checked);
              updateProgress();
            }
          } catch (_err) {
            cb.checked = !cb.checked;
            row?.classList.toggle("prepared", cb.checked);
            updateProgress();
          }
        } else {
          let saved = {};
          try {
            saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
          } catch (_err) {
            saved = {};
          }
          saved[docId] = cb.checked;
          localStorage.setItem(storageKey, JSON.stringify(saved));
        }
      });
    });
  }

  // 3. Confirmation dialog helper for destructive actions
  document.querySelectorAll("[data-confirm]").forEach((el) => {
    el.addEventListener("click", (ev) => {
      const msg = el.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(msg)) {
        ev.preventDefault();
      }
    });
  });

  // 4. Sync Date of Birth -> Age display hint in profile form
  const dobInput = document.getElementById("dobInput");
  const ageInput = document.getElementById("ageInput");
  if (dobInput && ageInput) {
    dobInput.addEventListener("change", () => {
      if (!dobInput.value) return;
      const dob = new Date(dobInput.value);
      const today = new Date();
      let age = today.getFullYear() - dob.getFullYear();
      const m = today.getMonth() - dob.getMonth();
      if (m < 0 || (m === 0 && today.getDate() < dob.getDate())) {
        age--;
      }
      if (age >= 0 && age <= 120) {
        ageInput.value = age;
      }
    });
  }

  // 5. Show/hide Telangana district dropdown based on selected state
  const stateSelect = document.getElementById("stateSelect");
  const districtInput = document.getElementById("districtWrapper");
  if (stateSelect && districtInput) {
    const toggleDistrictHelp = () => {
      const note = document.getElementById("telanganaDistrictNote");
      if (note) {
        note.style.display = stateSelect.value === "Telangana" ? "block" : "none";
      }
    };
    toggleDistrictHelp();
    stateSelect.addEventListener("change", toggleDistrictHelp);
  }
});
