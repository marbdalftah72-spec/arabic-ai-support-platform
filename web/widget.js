// Embeddable support chat widget (vanilla JS, no dependencies).
(function () {
  const api = (document.currentScript?.dataset.api || "");
  const session = "w-" + Math.random().toString(36).slice(2, 10);
  const fab = document.createElement("button");
  fab.className = "chat-fab"; fab.textContent = "كلمنا 💬";
  const box = document.createElement("div");
  box.className = "chat-box";
  box.innerHTML = `<div class="chat-head">مساعد الدعم</div>
    <div class="chat-log"></div>
    <form class="chat-form"><input placeholder="اكتب سؤالك..." aria-label="سؤالك">
    <button type="submit">إرسال</button></form>`;
  document.body.append(fab, box);
  const log = box.querySelector(".chat-log");
  const form = box.querySelector(".chat-form");
  const input = form.querySelector("input");
  function add(text, who) {
    const div = document.createElement("div");
    div.className = "msg " + who; div.textContent = text;
    log.append(div); log.scrollTop = log.scrollHeight;
    return div;
  }
  fab.onclick = () => {
    box.classList.toggle("open");
    if (!log.children.length)
      add("أهلًا بيك! اسألني عن المواعيد أو الحجز أو الأسعار.", "bot");
    input.focus();
  };
  form.onsubmit = async (event) => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question) return;
    add(question, "user"); input.value = "";
    const waiting = add("…", "bot");
    try {
      const res = await fetch(api + "/api/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, session_id: session, channel: "widget" })
      });
      const data = await res.json();
      waiting.textContent = data.text || data.error || "حدث خطأ، حاول مرة أخرى.";
      if (data.citations?.length) {
        const src = document.createElement("div");
        src.className = "muted";
        src.textContent = "المصدر: " + data.citations.map(c => c.title).join("، ");
        waiting.append(src);
      }
    } catch {
      waiting.textContent = "تعذر الاتصال بالخادم الآن.";
    }
    log.scrollTop = log.scrollHeight;
  };
})();
