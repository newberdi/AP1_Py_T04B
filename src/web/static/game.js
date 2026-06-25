const EMPTY = 0, PLAYER_X = 1, PLAYER_O = -1;
let authToken = null, currentUserId = null, currentUserLogin = null;
let gameId = null, grid = null, gameStatus = null;
let isPvP = false, playerXId = null, playerOId = null;
let playerXLogin = null, playerOLogin = null;
let mySymbol = null, gameOver = false, pollInterval = null;

const authPanel = document.getElementById("authPanel");
const gamePanel = document.getElementById("gamePanel");
const statusEl = document.getElementById("status");
const boardEl = document.getElementById("board");
const gameInfoEl = document.getElementById("gameInfo");
const gamesListEl = document.getElementById("gamesList");
const authMessageEl = document.getElementById("authMessage");
const userLoginEl = document.getElementById("userLogin");

// ==================== КЭШ ЛОГИНОВ ====================
const loginCache = {};
async function getLogin(userId) {
    if (!userId) return null;
    if (userId === currentUserId) {
        loginCache[userId] = currentUserLogin;
        return currentUserLogin;
    }
    if (loginCache[userId]) return loginCache[userId];
    try {
        const resp = await fetch(`/user/json/${userId}`, {
            headers: { "Authorization": "Basic " + authToken }
        });
        if (resp.ok) {
            const data = await resp.json();
            loginCache[userId] = data.login;
            return data.login;
        }
    } catch (e) {
        console.log("Не удалось получить логин для", userId);
    }
    return null;
}

// ==================== АВТОРИЗАЦИЯ ====================
async function signin() {
    const login = document.getElementById("loginInput").value.trim();
    const password = document.getElementById("passwordInput").value.trim();
    if (!login || !password) return showAuth("Введите логин и пароль", "error");
    authToken = btoa(login + ":" + password);
    const resp = await fetch("/auth/json/signin", {
        method: "POST", headers: { "Authorization": "Basic " + authToken }
    });
    const data = await resp.json();
    if (resp.ok) { currentUserId = data.id; currentUserLogin = login; showGame(); }
    else { authToken = null; showAuth(data.error, "error"); }
}

async function signup() {
    const login = document.getElementById("loginInput").value.trim();
    const password = document.getElementById("passwordInput").value.trim();
    if (!login || !password) return showAuth("Введите логин и пароль", "error");
    const resp = await fetch("/auth/json/signup", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ login, password })
    });
    const data = await resp.json();
    if (resp.ok) { authToken = btoa(login + ":" + password); currentUserId = data.id; currentUserLogin = login; showGame(); }
    else showAuth(data.error, "error");
}

function logout() {
    authToken = null; currentUserId = null; currentUserLogin = null;
    gameId = null; grid = null; stopPolling();
    authPanel.classList.remove("hidden"); gamePanel.classList.add("hidden");
    document.getElementById("loginInput").value = "";
    document.getElementById("passwordInput").value = "";
    authMessageEl.innerHTML = ""; renderBoard();
}

function showAuth(msg, cls) {
    authMessageEl.innerHTML = msg ? `<div class="auth-message ${cls}">${msg}</div>` : "";
}

function showGame() {
    authPanel.classList.add("hidden"); gamePanel.classList.remove("hidden");
    userLoginEl.textContent = currentUserLogin;
    updateStatusDisplay();
    loadAvailableGames(); renderBoard();
}

// ==================== ОТРИСОВКА ПОЛЯ ====================
function renderBoard() {
    boardEl.innerHTML = "";
    for (let i = 0; i < 3; i++) {
        for (let j = 0; j < 3; j++) {
            const cell = document.createElement("div");
            cell.classList.add("cell");
            if (grid && grid[i][j] === PLAYER_X) {
                cell.textContent = "✕"; cell.classList.add("x", "disabled");
            } else if (grid && grid[i][j] === PLAYER_O) {
                cell.textContent = "○"; cell.classList.add("o", "disabled");
            } else if (grid && grid[i][j] === EMPTY && canMove()) {
                cell.addEventListener("click", () => makeMove(i, j));
            } else {
                cell.classList.add("disabled");
            }
            boardEl.appendChild(cell);
        }
    }
}

function canMove() {
    if (!grid || gameOver || !gameStatus) return false;
    if (isPvP) {
        return (gameStatus === "player_x_turn" && mySymbol === PLAYER_X) || 
               (gameStatus === "player_o_turn" && mySymbol === PLAYER_O);
    }
    return gameStatus === "player_x_turn" && mySymbol === PLAYER_X;
}

// ==================== ОТОБРАЖЕНИЕ СТАТУСА ====================
function getStatusTextAndClass() {
    if (!gameId || !gameStatus) return { text: "Готов к игре! Выберите режим.", cls: "info" };
    
    if (gameStatus === "player_x_wins") {
        if (currentUserId === playerXId) return { text: "🏆 Вы победили!", cls: "active" };
        if (playerXLogin) return { text: `🏆 Победил ${playerXLogin}!`, cls: "active" };
        return { text: "🏆 Победил X!", cls: "active" };
    }
    if (gameStatus === "player_o_wins") {
        if (!isPvP && !playerOId) return { text: "🤖 Компьютер победил!", cls: "error" };
        if (currentUserId === playerOId) return { text: "🏆 Вы победили!", cls: "active" };
        if (playerOLogin) return { text: `🏆 Победил ${playerOLogin}!`, cls: "active" };
        return { text: "🏆 Победил O!", cls: "active" };
    }
    if (gameStatus === "draw") return { text: "🤝 Ничья!", cls: "draw" };
    
    if (gameStatus === "waiting_for_players") {
        return { text: "⏳ Ожидание второго игрока...", cls: "waiting" };
    }
    
    if (gameStatus === "player_x_turn") {
        if (mySymbol === PLAYER_X) return { text: "🎯 Ваш ход (X)", cls: "active" };
        if (playerXLogin) return { text: `⏳ Ход игрока ${playerXLogin} (X)`, cls: "waiting" };
        return { text: "⏳ Ход игрока X", cls: "waiting" };
    }
    
    if (gameStatus === "player_o_turn") {
        if (mySymbol === PLAYER_O) return { text: "🎯 Ваш ход (O)", cls: "active" };
        if (!isPvP && !playerOId) return { text: "🤖 Компьютер думает...", cls: "waiting" };
        if (playerOLogin) return { text: `⏳ Ход игрока ${playerOLogin} (O)`, cls: "waiting" };
        return { text: "⏳ Ход игрока O", cls: "waiting" };
    }
    
    return { text: "", cls: "info" };
}

function updateStatusDisplay() {
    const { text, cls } = getStatusTextAndClass();
    setStatus(text, cls);
}

function setStatus(text, cls) { 
    statusEl.textContent = text; 
    statusEl.className = "status " + (cls || ""); 
}

// ==================== ИНФОБЛОК ====================
function updateGameInfo() {
    if (!gameId) { gameInfoEl.innerHTML = ""; return; }
    
    const statuses = {
        waiting_for_players: "Ожидание", player_x_turn: "Ход X",
        player_o_turn: "Ход O", player_x_wins: "Победил X!",
        player_o_wins: "Победил O!", draw: "Ничья"
    };
    
    let info = `<div class="game-info-row"><span class="label">игра</span><span class="value highlight">${gameId.substring(0, 8)}...</span></div>`;
    
    const xDisplay = (currentUserId === playerXId) ? "Вы" : (playerXLogin || "...");
    info += `<div class="game-info-row"><span class="label">X</span><span class="value x-color">${xDisplay}</span></div>`;
    
    let oDisplay;
    if (currentUserId === playerOId) {
        oDisplay = "Вы";
    } else if (playerOLogin) {
        oDisplay = playerOLogin;
    } else if (isPvP) {
        oDisplay = "ждём...";
    } else {
        oDisplay = "комп";
    }
    info += `<div class="game-info-row"><span class="label">O</span><span class="value o-color">${oDisplay}</span></div>`;
    
    info += `<div class="game-info-row"><span class="label">статус</span><span class="value">${statuses[gameStatus] || ""}</span></div>`;
    gameInfoEl.innerHTML = info;
    
    updateStatusDisplay();
}

// ==================== ИГРОВЫЕ ДЕЙСТВИЯ ====================
async function createGame(pvp) {
    const resp = await fetch("/game/json/create", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Basic " + authToken },
        body: JSON.stringify({ is_pvp: pvp })
    });
    const data = await resp.json();
    if (resp.ok) {
        await setupGame(data);
        loadAvailableGames();
    }
}

async function setupGame(data) {
    gameId = data.id; 
    grid = data.board.grid; 
    gameStatus = data.status;
    isPvP = data.is_pvp; 
    playerXId = data.player_x_id; 
    playerOId = data.player_o_id;
    
    playerXLogin = null;
    playerOLogin = null;
    
    gameOver = (gameStatus === "player_x_wins" || gameStatus === "player_o_wins" || gameStatus === "draw");
    
    if (currentUserId === playerXId) {
        mySymbol = PLAYER_X;
        loginCache[currentUserId] = currentUserLogin;
        playerXLogin = currentUserLogin;
    } else if (currentUserId === playerOId) {
        mySymbol = PLAYER_O;
        loginCache[currentUserId] = currentUserLogin;
        playerOLogin = currentUserLogin;
    } else if (!isPvP && playerXId === currentUserId) {
        mySymbol = PLAYER_X;
        loginCache[currentUserId] = currentUserLogin;
        playerXLogin = currentUserLogin;
    } else {
        mySymbol = null;
    }
    
    if (playerXId && playerXId !== currentUserId) {
        playerXLogin = await getLogin(playerXId);
    }
    if (playerOId && playerOId !== currentUserId) {
        playerOLogin = await getLogin(playerOId);
    }
    
    updateGameInfo(); 
    renderBoard(); 
    
    if (!gameOver && !canMove()) startPolling();
    else if (gameOver) stopPolling();
}

async function joinGame(gid) {
    const resp = await fetch(`/game/json/${gid}/join`, {
        method: "POST", headers: { "Authorization": "Basic " + authToken }
    });
    const data = await resp.json();
    if (resp.ok) { 
        await setupGame(data); 
        loadAvailableGames(); 
    }
    else alert(data.error);
}

async function makeMove(row, col) {
    if (!canMove()) return;
    
    const symbol = mySymbol;
    const newGrid = grid.map(r => [...r]); 
    newGrid[row][col] = symbol;
    grid = newGrid; 
    renderBoard(); 
    setStatus("⏳ Ожидание...", "waiting");
    
    const resp = await fetch(`/game/json/${gameId}/move`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Basic " + authToken },
        body: JSON.stringify({ row, col })
    });
    const data = await resp.json();
    
    if (resp.ok) {
        await setupGame(data);
    } else { 
        setStatus("❌ " + data.error, "error"); 
        await reloadGame(); 
    }
}

// ==================== СПИСОК ИГР ====================
async function loadAvailableGames() {
    const resp = await fetch("/games/json", { headers: { "Authorization": "Basic " + authToken } });
    const data = await resp.json();
    gamesListEl.innerHTML = data.length ? "" : '<li style="color: #555; justify-content: center;">Нет доступных игр</li>';
    for (const g of data) {
        if (g.player_x_id === currentUserId) continue;
        const creatorLogin = await getLogin(g.player_x_id);
        const li = document.createElement("li");
        li.innerHTML = `<div><span class="game-id">${g.id.substring(0, 8)}...</span><br><span class="game-creator">создал: ${creatorLogin || "..."}</span></div><button class="btn btn-warning btn-sm" onclick="joinGame('${g.id}')">Войти</button>`;
        gamesListEl.appendChild(li);
    }
}

async function reloadGame() {
    if (!gameId) return;
    const resp = await fetch(`/game/json/${gameId}`, { headers: { "Authorization": "Basic " + authToken } });
    if (resp.ok) { 
        const data = await resp.json(); 
        await setupGame(data); 
    }
}

// ==================== АВТООБНОВЛЕНИЕ ====================
function startPolling() { 
    stopPolling(); 
    pollInterval = setInterval(async () => { 
        if (gameId && !gameOver && !canMove()) await reloadGame(); 
    }, 3000); 
}

function stopPolling() { 
    if (pollInterval) { clearInterval(pollInterval); pollInterval = null; } 
}

// ==================== ИНИЦИАЛИЗАЦИЯ ====================
renderBoard(); 
setStatus("Войдите или зарегистрируйтесь", "info");