let allEvents = [];
const selectedIds = new Set();

// Grab DOM elements once
const grid = document.getElementById("events-grid");
const searchInput = document.getElementById("search-input");
const priceFilter = document.getElementById("price-filter");
const sourceCheckboxes = document.querySelectorAll(".source-checkbox");
const visibleCount = document.getElementById("visible-count");
const selectedCount = document.getElementById("selected-count");
const exportBtn = document.getElementById("export-btn");

// 1. Load events directly from static JSON (works on GitHub Pages & locally)
async function loadEvents() {
    try {
        const response = await fetch("./data/events.json");
        const data = await response.json();
        allEvents = Array.isArray(data) ? data : (data.events || []);
        render();
    } catch (err) {
        console.error("Failed to fetch events:", err);
        grid.innerHTML = `<p class="text-sm text-zinc-400 col-span-full">Failed to load events.</p>`;
    }
}

// 2. Formatting helpers
function formatEventDate(isoString) {
    if (!isoString) return "TBA";
    const date = new Date(isoString);
    const dayPart = date.toLocaleDateString("en-GB", {
        weekday: "short",
        month: "short",
        day: "numeric",
    });
    const timePart = date.toLocaleTimeString("en-GB", {
        hour: "2-digit",
        minute: "2-digit",
    });
    return `${dayPart} · ${timePart}`;
}

function getMinPrice(tickets) {
    if (!tickets || tickets.length === 0) return null;
    const numericPrices = tickets
        .map(t => t.price)
        .filter(p => typeof p === "number" && !Number.isNaN(p));
    if (numericPrices.length === 0) return null;
    return Math.min(...numericPrices);
}

function formatEventPrice(tickets) {
    const minPrice = getMinPrice(tickets);
    if (minPrice === null) return "Check site";
    if (minPrice === 0) return "Free";
    return `€${minPrice % 1 === 0 ? minPrice : minPrice.toFixed(2)}`;
}

// 3. Build HTML for a single event card
function createCardHTML(ev) {
    const isSelected = selectedIds.has(ev.id);
    // Fallback supports both "start_time" and "start time"
    const startTime = ev.start_time || ev["start time"];
    const dateLabel = formatEventDate(startTime);
    const priceLabel = formatEventPrice(ev.tickets);

    return `
        <article class="group rounded-lg border p-4 flex flex-col justify-between gap-4 transition
            ${isSelected
                ? "border-[#EA580C]/70 bg-[#EA580C]/[0.06]"
                : "border-white/[0.07] bg-white/[0.025] hover:bg-white/[0.045] hover:border-white/[0.15]"}">
            
            <div class="space-y-2.5">
                <div class="flex items-center justify-between gap-2 text-[11px]">
                    <span class="font-mono-meta uppercase tracking-wider text-zinc-400">${dateLabel}</span>
                    <span class="uppercase tracking-wider text-zinc-500 font-medium truncate">${ev.source}</span>
                </div>

                <h2 class="text-[15px] font-semibold leading-snug text-zinc-100 line-clamp-2">
                    ${ev.title}
                </h2>

                <p class="text-xs leading-relaxed text-zinc-400 line-clamp-2">
                    ${ev.info || ""}
                </p>
            </div>

            <div class="pt-3 border-t border-white/[0.06] flex items-center justify-between gap-3">
                <div class="min-w-0">
                    <p class="text-xs text-zinc-300 truncate">${ev.place}</p>
                    <p class="font-mono-meta text-[11px] text-zinc-500 mt-0.5">${priceLabel} · ${ev.type}</p>
                </div>

                <div class="flex items-center gap-2 shrink-0">
                    <a href="${ev.url}" target="_blank" rel="noopener noreferrer"
                       class="px-2.5 py-1 rounded border border-white/[0.08] bg-white/[0.03] hover:bg-white/[0.08] text-xs text-zinc-300 transition">
                        Details ↗
                    </a>
                    <button type="button" data-select-id="${ev.id}" title="Select for .ics export"
                        class="h-7 w-7 rounded-full border flex items-center justify-center transition cursor-pointer
                        ${isSelected
                            ? "border-[#EA580C] bg-[#EA580C]/20"
                            : "border-white/[0.12] bg-white/[0.02] hover:border-zinc-400"}">
                        <span class="h-2.5 w-2.5 rounded-full transition
                            ${isSelected ? "bg-[#EA580C]" : "bg-transparent border border-zinc-500"}">
                        </span>
                    </button>
                </div>
            </div>
        </article>
    `;
}

// 4. Filter and render all visible cards
function render() {
    const query = searchInput.value.trim().toLowerCase();
    const maxPriceMode = priceFilter.value;
    const activeSources = new Set(
        Array.from(sourceCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value)
    );

    const filtered = allEvents.filter(ev => {
        if (!activeSources.has(ev.source)) return false;

        if (query) {
            const haystack = `${ev.title} ${ev.place} ${ev.info || ""} ${ev.type}`.toLowerCase();
            if (!haystack.includes(query)) return false;
        }

        if (maxPriceMode !== "all") {
            const minPrice = getMinPrice(ev.tickets);
            if (maxPriceMode === "free" && minPrice !== 0) return false;
            if (maxPriceMode === "5" && (minPrice === null || minPrice > 5)) return false;
        }

        return true;
    });

    visibleCount.textContent = `${filtered.length} ${filtered.length === 1 ? "event" : "events"}`;
    selectedCount.textContent = selectedIds.size;
    exportBtn.disabled = selectedIds.size === 0;

    if (filtered.length === 0) {
        grid.innerHTML = `<p class="text-xs text-zinc-500 col-span-full py-10 text-center">No events match your current filters.</p>`;
        return;
    }

    grid.innerHTML = filtered.map(createCardHTML).join("");
}

// 5. Event Listeners
searchInput.addEventListener("input", render);
priceFilter.addEventListener("change", render);
sourceCheckboxes.forEach(cb => cb.addEventListener("change", render));

// Event delegation for card circle-select buttons
grid.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-select-id]");
    if (!btn) return;

    const id = btn.dataset.selectId;
    if (selectedIds.has(id)) {
        selectedIds.delete(id);
    } else {
        selectedIds.add(id);
    }
    render();
});

// 6. Client-side .ics generator & download
function escapeIcsText(text) {
    return String(text || "")
        .replace(/\\/g, "\\\\")
        .replace(/;/g, "\\;")
        .replace(/,/g, "\\,")
        .replace(/\r?\n/g, "\\n");
}

function toIcsTimestamp(isoString) {
    // Converts "2026-12-17T19:00:00" -> "20261217T190000"
    return isoString.replace(/[-:]/g, "").slice(0, 15);
}

function buildIcsString(events) {
    const nowStamp = new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
    const lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Delft Events Aggregator//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ];

    for (const ev of events) {
        const startRaw = ev.start_time || ev["start time"];
        const endRaw = ev.end_time || ev["end time"] || startRaw;
        if (!startRaw) continue;

        const descParts = [`Source: ${ev.source || ""}`];
        if (ev.info) descParts.push(ev.info);
        if (ev.url) descParts.push(`Link: ${ev.url}`);

        lines.push(
            "BEGIN:VEVENT",
            `UID:${ev.id}@delft-events`,
            `DTSTAMP:${nowStamp}`,
            `DTSTART:${toIcsTimestamp(startRaw)}`,
            `DTEND:${toIcsTimestamp(endRaw)}`,
            `SUMMARY:${escapeIcsText(ev.title || "Event")}`,
            `LOCATION:${escapeIcsText(ev.place || "")}`,
            `DESCRIPTION:${escapeIcsText(descParts.join("\n"))}`,
            `URL:${ev.url || ""}`,
            "END:VEVENT"
        );
    }

    lines.push("END:VCALENDAR");
    return lines.join("\r\n") + "\r\n";
}

exportBtn.addEventListener("click", () => {
    if (selectedIds.size === 0) return;

    const chosen = allEvents.filter(ev => selectedIds.has(ev.id));
    const icsContent = buildIcsString(chosen);
    const blob = new Blob([icsContent], { type: "text/calendar;charset=utf-8" });
    const downloadUrl = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = downloadUrl;
    a.download = "delft_events.ics";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(downloadUrl);
});
// Start
loadEvents();