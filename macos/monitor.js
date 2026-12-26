const el = selector => document.querySelector(selector);
const clock = new Intl.DateTimeFormat("en-GB", {hour:"2-digit", minute:"2-digit", second:"2-digit", hourCycle:"h23"});
const tick = () => { el("time").textContent = clock.format(new Date()); };
tick();
setInterval(tick, 1000);

let previous = "";
function render(state) {
    const snapshot = JSON.stringify(state);
    if (previous === snapshot) return;
    el("#notice").textContent = "";
    document.title = el("h1").textContent = state.monitor_title;
    el("b").textContent = state.count;
    const logo = state.logo_version ? "/logo.png?v=" + encodeURIComponent(state.logo_version) : "/nep.svg";
    if (el("img").getAttribute("src") !== logo) el("img").src = logo;
    el("main").replaceChildren(...state.queue.map(cue => {
        const row = document.createElement("div");
        row.textContent = cue.name;
        const n = parseInt(cue.color.slice(1), 16);
        row.style.backgroundColor = cue.color;
        row.style.color = ((n >> 16)*299 + (n >> 8 & 255)*587 + (n & 255)*114) > 150000 ? "black" : "white";
        return row;
    }));
    previous = snapshot;
    fit();
}
function fit() {
    for (const row of el("main").children) {
        row.style.fontSize = "";
        let size = parseFloat(getComputedStyle(row).fontSize);
        while (row.scrollHeight > row.clientHeight && size > 9) {
            row.style.fontSize = (--size) + "px";
        }
    }
}
window.addEventListener("resize", fit);
async function poll() {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 2000);
    try {
        const result = await fetch("/api/state", {cache:"no-store", signal:controller.signal});
        if (!result.ok) throw Error();
        render(await result.json());
    } catch {
        previous = "";
        el("main").replaceChildren();
        el("b").textContent = "—";
        el("#notice").textContent = "OFFLINE · Reconnecting…";
    } finally {
        clearTimeout(timeout);
        setTimeout(poll, previous ? 250 : 1000);
    }
}
poll();
