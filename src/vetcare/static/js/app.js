document.addEventListener("DOMContentLoaded", () => {
  const vetSelect = document.getElementById("book-vet-id");
  const dateInput = document.getElementById("book-slot-date");
  const slotsContainer = document.getElementById("slots-grid");
  const selectedTimeInput = document.getElementById("book-slot-time");
  const slotStatusText = document.getElementById("slot-status-text");

  function bindSlotButtons() {
    if (!slotsContainer || !selectedTimeInput) return;
    const buttons = slotsContainer.querySelectorAll(".slot-btn");
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        buttons.forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        selectedTimeInput.value = btn.dataset.time || btn.textContent.trim();
        if (slotStatusText) {
          slotStatusText.textContent = `Выбранное время: ${selectedTimeInput.value}`;
        }
      });
    });
  }

  async function refreshSlots() {
    if (!vetSelect || !dateInput || !slotsContainer) return;
    const vetId = vetSelect.value;
    const targetDate = dateInput.value;
    if (!vetId || !targetDate) return;

    try {
      const resp = await fetch(
        `/api/slots?vet_id=${encodeURIComponent(vetId)}&target_date=${encodeURIComponent(targetDate)}`
      );
      const data = await resp.json();
      slotsContainer.innerHTML = "";
      if (!data.ok || !Array.isArray(data.slots) || data.slots.length === 0) {
        selectedTimeInput.value = "";
        slotsContainer.innerHTML = '<span class="muted">Нет свободных слотов на выбранную дату.</span>';
        if (slotStatusText) slotStatusText.textContent = "Выберите другую дату или врача.";
        return;
      }

      data.slots.forEach((slot, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = idx === 0 ? "slot-btn selected" : "slot-btn";
        btn.dataset.time = slot.iso;
        btn.textContent = slot.label;
        slotsContainer.appendChild(btn);
      });
      selectedTimeInput.value = data.slots[0].iso;
      if (slotStatusText) {
        slotStatusText.textContent = `Выбранное время: ${selectedTimeInput.value} (доступно слотов: ${data.slots.length})`;
      }
      bindSlotButtons();
    } catch {
      if (slotStatusText) {
        slotStatusText.textContent = "Не удалось обновить слоты автоматически.";
      }
    }
  }

  bindSlotButtons();
  if (vetSelect && dateInput && slotsContainer) {
    vetSelect.addEventListener("change", refreshSlots);
    dateInput.addEventListener("change", refreshSlots);
  }
});
