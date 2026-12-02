const searchForm = document.querySelector(".search-tools");

if (searchForm) {
    const input = document.getElementById("song-search");
    const clear = searchForm.querySelector(".clear-search");
    const count = document.getElementById("song-count");
    const empty = document.querySelector(".empty-state");

    function normalizeTitle(text) {
        return text.toLowerCase().normalize("NFKD")
            .replace(/[\u0300-\u036f'’]/g, "")
            .replace(/[^a-z0-9]+/g, " ").trim();
    }

    const songs = Array.from(document.querySelectorAll("#song-list li"), item => ({
        item,
        title: normalizeTitle(item.textContent)
    }));

    function filterSongs() {
        const query = normalizeTitle(input.value);
        const words = query.split(" ").filter(Boolean);
        let matches = 0;
        for (const { item, title } of songs) {
            item.hidden = !words.every(word => title.includes(word));
            if (!item.hidden) matches++;
        }
        count.textContent = matches === 1 ? "1 song" : matches + " songs";
        empty.hidden = matches > 0;
        clear.hidden = input.value.length === 0;
    }

    input.addEventListener("input", filterSongs);
    clear.addEventListener("click", () => {
        input.value = "";
        filterSongs();
        input.focus();
    });
    searchForm.addEventListener("submit", event => {
        event.preventDefault();
        const visible = document.querySelectorAll("#song-list li:not([hidden]) a");
        if (visible.length === 1) visible[0].click();
        else if (visible.length) visible[0].focus();
    });
    window.addEventListener("pageshow", filterSongs);
    filterSongs();
    searchForm.hidden = false;
}

const typeButton = document.querySelector(".type-toggle");

if (typeButton) {
    const preference = "troop380-large-type";
    function setType(large) {
        document.documentElement.classList.toggle("large-type", large);
        typeButton.setAttribute("aria-pressed", String(large));
    }
    function restoreType() {
        try { setType(localStorage.getItem(preference) === "true"); }
        catch { /* The button also works without persistent storage. */ }
    }
    typeButton.addEventListener("click", () => {
        const large = typeButton.getAttribute("aria-pressed") !== "true";
        setType(large);
        try { localStorage.setItem(preference, String(large)); } catch {}
    });
    window.addEventListener("pageshow", restoreType);
    restoreType();
    typeButton.hidden = false;
}
