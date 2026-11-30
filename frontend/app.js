// ① 화면: 버튼 → fetch로 서버에 요청 → 응답(JSON)을 화면에 그린다
const API = "http://127.0.0.1:8000";   // ② 서버 주소 (화면과 포트가 달라서 CORS가 필요하다)
let token = null;                        // 로그인하면 서버가 준 토큰을 기억한다

async function call(method, path, body) {
  const started = performance.now();
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;   // ⑦ 인증: 토큰을 헤더에 붙인다
  try {
    const res = await fetch(API + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
    const data = await res.json();
    log(`${method} ${path} → ${res.status} (${Math.round(performance.now() - started)}ms)`, res.ok);
    if (!res.ok) throw new Error(`${data.code}: ${data.message}`);
    return data;
  } catch (err) {
    if (err instanceof TypeError) {
      // 서버가 꺼져 있거나 CORS에 막히면 응답을 읽을 수 없다 → 개발자 도구(F12) Console 확인
      log(`${method} ${path} → 실패: 서버 꺼짐 또는 CORS 차단 (F12 → Console 확인)`, false);
    }
    alert(err.message);
    throw err;
  }
}

function log(text, ok) {
  const li = document.createElement("li");
  li.textContent = text;
  li.className = ok ? "ok" : "fail";
  document.querySelector("#log").prepend(li);
}

function fill(selector, items, render) {
  document.querySelector(selector).innerHTML = items.map(render).join("");
}

document.querySelector("#load-menus").onclick = async () => {
  const menus = await call("GET", "/menus");
  fill("#menus", menus, (m) => `<li>${m.name} — ${m.price.toLocaleString()}원</li>`);
  fill("#menu-select", menus, (m) => `<option value="${m.id}">${m.name}</option>`);
};

document.querySelector("#login").onclick = async () => {
  const data = await call("POST", "/auth/login", {
    username: document.querySelector("#username").value,
    password: document.querySelector("#password").value,
  });
  token = data.token;
  document.querySelector("#who").textContent = `${data.username} 로그인됨`;
};

document.querySelector("#order").onclick = async () => {
  const order = await call("POST", "/orders", {
    menu_id: Number(document.querySelector("#menu-select").value),
    quantity: Number(document.querySelector("#qty").value),
  });
  alert(`${order.name} ${order.quantity}개 주문 완료 (${order.total_price.toLocaleString()}원)`);
};

document.querySelector("#my-orders").onclick = async () => {
  const orders = await call("GET", "/orders");
  fill("#orders", orders, (o) => `<li>#${o.id} ${o.name} × ${o.quantity} = ${o.total_price.toLocaleString()}원</li>`);
};

document.querySelector("#recommend").onclick = async () => {
  document.querySelector("#ai").textContent = "생각 중…";
  const data = await call("POST", "/ai/recommend", { mood: document.querySelector("#mood").value });
  document.querySelector("#ai").textContent = `[${data.source}] ${data.text}`;
};
