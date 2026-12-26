// ==================== Configuration ====================
const PORTO_LAT = 41.1496;
const PORTO_LON = -8.6109;

// ==================== Utilities ====================
function getCurrentDate() {
    const now = new Date();
    return now.toLocaleDateString('pt-PT', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatCurrency(value, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(value);
}

function timeAgo(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 60) return `há ${diffMins} min`;
    if (diffHours < 24) return `há ${diffHours} h`;
    return `há ${diffDays} d`;
}

// ==================== LocalStorage Helpers ====================
function getStorage(key) {
    const data = localStorage.getItem(key);
    return data ? JSON.parse(data) : [];
}

function setStorage(key, value) {
    localStorage.setItem(key, JSON.stringify(value));
}

function setupViewToggle() {
    const shell = document.querySelector('.app-shell');
    const buttons = document.querySelectorAll('[data-view-toggle]');
    const savedMode = localStorage.getItem('dashboard-view-mode');
    const initialMode = savedMode === 'mobile' || savedMode === 'desktop'
        ? savedMode
        : window.matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop';

    function setViewMode(mode) {
        shell.dataset.viewMode = mode;
        buttons.forEach(button => {
            const isActive = button.dataset.viewToggle === mode;
            button.setAttribute('aria-pressed', String(isActive));
        });
        localStorage.setItem('dashboard-view-mode', mode);
    }

    buttons.forEach(button => {
        button.addEventListener('click', () => setViewMode(button.dataset.viewToggle));
    });
    setViewMode(initialMode);
}

// ==================== Weather ====================
async function loadWeather() {
    try {
        const url = `https://api.open-meteo.com/v1/forecast?latitude=${PORTO_LAT}&longitude=${PORTO_LON}&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m&timezone=Europe/Lisbon`;
        const response = await fetch(url);
        const data = await response.json();
        const current = data.current;

        const weatherCodes = {
            0: { desc: 'Céu limpo', icon: '☀️' },
            1: { desc: 'Principalmente limpo', icon: '🌤️' },
            2: { desc: 'Parcialmente nublado', icon: '⛅' },
            3: { desc: 'Nublado', icon: '☁️' },
            45: { desc: 'Nevoeiro', icon: '🌫️' },
            48: { desc: 'Nevoeiro com geada', icon: '🌫️' },
            51: { desc: 'Garoa leve', icon: '🌦️' },
            53: { desc: 'Garoa moderada', icon: '🌦️' },
            55: { desc: 'Garoa densa', icon: '🌧️' },
            61: { desc: 'Chuva leve', icon: '🌧️' },
            63: { desc: 'Chuva moderada', icon: '🌧️' },
            65: { desc: 'Chuva forte', icon: '🌧️' },
            71: { desc: 'Neve leve', icon: '🌨️' },
            73: { desc: 'Neve moderada', icon: '🌨️' },
            75: { desc: 'Neve forte', icon: '🌨️' },
            80: { desc: 'Aguaceiros leves', icon: '🌦️' },
            81: { desc: 'Aguaceiros moderados', icon: '🌧️' },
            82: { desc: 'Aguaceiros violentos', icon: '⛈️' },
            95: { desc: 'Trovoada', icon: '⛈️' },
            96: { desc: 'Trovoada com granizo', icon: '⛈️' },
            99: { desc: 'Trovoada com granizo forte', icon: '⛈️' }
        };

        const weather = weatherCodes[current.weather_code] || { desc: 'Desconhecido', icon: '🌡️' };

        document.getElementById('weather-content').innerHTML = `
            <div class="weather-main">
                <div class="weather-icon">${weather.icon}</div>
                <div class="weather-temp">${Math.round(current.temperature_2m)}°C</div>
                <div class="weather-desc">${weather.desc}</div>
            </div>
            <div class="weather-details">
                <div class="weather-detail">
                    <div class="weather-detail-label">Sensação</div>
                    <div class="weather-detail-value">${Math.round(current.apparent_temperature)}°C</div>
                </div>
                <div class="weather-detail">
                    <div class="weather-detail-label">Humidade</div>
                    <div class="weather-detail-value">${current.relative_humidity_2m}%</div>
                </div>
                <div class="weather-detail">
                    <div class="weather-detail-label">Vento</div>
                    <div class="weather-detail-value">${Math.round(current.wind_speed_10m)} km/h</div>
                </div>
            </div>
        `;
    } catch (error) {
        document.getElementById('weather-content').innerHTML = `
            <div class="empty-state">Erro ao carregar meteorologia</div>
        `;
    }
}

// ==================== Stocks ====================
async function loadStocks() {
    const stocksContent = document.getElementById('stocks-content');
    let stocksHTML = '';

    // Bitcoin via CoinGecko
    try {
        const btcResponse = await fetch('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true');
        const btcData = await btcResponse.json();
        const btc = btcData.bitcoin;

        stocksHTML += `
            <div class="stock-item">
                <div class="stock-info">
                    <h3>Bitcoin</h3>
                    <p>BTC</p>
                </div>
                <div class="stock-price">
                    <div class="stock-price-value">${formatCurrency(btc.usd)}</div>
                    <div class="stock-change ${btc.usd_24h_change >= 0 ? 'positive' : 'negative'}">
                        ${btc.usd_24h_change >= 0 ? '+' : ''}${btc.usd_24h_change.toFixed(2)}%
                    </div>
                </div>
            </div>
        `;
    } catch (error) {
        stocksHTML += `
            <div class="stock-item">
                <div class="stock-info">
                    <h3>Bitcoin</h3>
                    <p>BTC</p>
                </div>
                <div class="stock-price">
                    <div class="stock-price-value">--</div>
                </div>
            </div>
        `;
    }

    // S&P 500 via stooq
    try {
        const spResponse = await fetch('https://stooq.com/q/l/?s=%5Espx&f=sd2t2c&e=csv');
        const spText = await spResponse.text();
        const lines = spText.trim().split('\n');

        if (lines.length >= 2) {
            const values = lines[1].split(',');
            if (values.length >= 7) {
                const closePrice = parseFloat(values[6]);

                stocksHTML += `
                    <div class="stock-item">
                        <div class="stock-info">
                            <h3>S&P 500</h3>
                            <p>SPX</p>
                        </div>
                        <div class="stock-price">
                            <div class="stock-price-value">${formatCurrency(closePrice)}</div>
                            <div class="stock-change">—</div>
                        </div>
                    </div>
                `;
            }
        }
    } catch (error) {
        stocksHTML += `
            <div class="stock-item">
                <div class="stock-info">
                    <h3>S&P 500</h3>
                    <p>SPX</p>
                </div>
                <div class="stock-price">
                    <div class="stock-price-value">--</div>
                </div>
            </div>
        `;
    }

    stocksContent.innerHTML = stocksHTML || '<div class="empty-state">Erro ao carregar dados</div>';
}

// ==================== Calendar ====================
function loadCalendar() {
    // Mock data - in a real app, integrate with Google Calendar API
    const today = new Date();
    const events = [
        { day: 1, title: 'Reunião de equipa', time: '14:00', location: 'Escritório' },
        { day: 3, title: 'Consulta no dentista', time: '17:00', location: 'Clínica' },
        { day: 5, title: 'Prazo do projeto', time: '09:00', location: '' }
    ];

    let html = '';
    for (let i = 0; i < 7; i++) {
        const date = new Date(today);
        date.setDate(date.getDate() + i);

        const dayEvents = events.filter(e => e.day === i);
        const dateStr = date.toLocaleDateString('pt-PT', {
            weekday: 'short',
            day: 'numeric',
            month: 'short'
        });

        html += `
            <div class="calendar-day">
                <div class="calendar-date">${dateStr}</div>
                ${dayEvents.length === 0
                    ? '<div class="no-events">Sem eventos</div>'
                    : dayEvents.map(e => `
                        <div class="calendar-event">
                            <div class="calendar-event-title">${e.title}</div>
                            <div class="calendar-event-time">🕐 ${e.time}${e.location ? ` · 📍 ${e.location}` : ''}</div>
                        </div>
                    `).join('')
                }
            </div>
        `;
    }

    document.getElementById('calendar-content').innerHTML = html;
}

// ==================== Tasks ====================
function loadTasks() {
    const tasks = getStorage('tasks');
    const content = document.getElementById('tasks-content');

    if (tasks.length === 0) {
        content.innerHTML = '<div class="empty-state">Sem tarefas para hoje</div>';
        return;
    }

    content.innerHTML = tasks.map(task => `
        <div class="list-item">
            <input type="checkbox" ${task.completed ? 'checked' : ''} onchange="toggleTask(${task.id})">
            <span class="list-item-text ${task.completed ? 'completed' : ''}">${task.title}</span>
            <span class="priority-badge priority-${task.priority}">${task.priority}</span>
            <button class="list-item-delete" onclick="deleteTask(${task.id})">×</button>
        </div>
    `).join('');
}

function addTask() {
    const input = document.getElementById('task-input');
    const title = input.value.trim();
    if (!title) return;

    const tasks = getStorage('tasks');
    tasks.push({
        id: Date.now(),
        title: title,
        completed: false,
        priority: 'medium'
    });
    setStorage('tasks', tasks);
    input.value = '';
    loadTasks();
}

function toggleTask(id) {
    const tasks = getStorage('tasks');
    const task = tasks.find(t => t.id === id);
    if (task) {
        task.completed = !task.completed;
        setStorage('tasks', tasks);
        loadTasks();
    }
}

function deleteTask(id) {
    const tasks = getStorage('tasks').filter(t => t.id !== id);
    setStorage('tasks', tasks);
    loadTasks();
}

// ==================== Shopping List ====================
function loadShoppingList() {
    const items = getStorage('shopping');
    const content = document.getElementById('shopping-content');

    if (items.length === 0) {
        content.innerHTML = '<div class="empty-state">Lista vazia</div>';
        return;
    }

    content.innerHTML = items.map(item => `
        <div class="list-item">
            <input type="checkbox" ${item.completed ? 'checked' : ''} onchange="toggleShoppingItem(${item.id})">
            <span class="list-item-text ${item.completed ? 'completed' : ''}">${item.name}</span>
            <button class="list-item-delete" onclick="deleteShoppingItem(${item.id})">×</button>
        </div>
    `).join('');
}

function addShoppingItem() {
    const input = document.getElementById('shopping-input');
    const name = input.value.trim();
    if (!name) return;

    const items = getStorage('shopping');
    items.push({
        id: Date.now(),
        name: name,
        completed: false
    });
    setStorage('shopping', items);
    input.value = '';
    loadShoppingList();
}

function toggleShoppingItem(id) {
    const items = getStorage('shopping');
    const item = items.find(i => i.id === id);
    if (item) {
        item.completed = !item.completed;
        setStorage('shopping', items);
        loadShoppingList();
    }
}

function deleteShoppingItem(id) {
    const items = getStorage('shopping').filter(i => i.id !== id);
    setStorage('shopping', items);
    loadShoppingList();
}

// ==================== News ====================
function createNewsItem(article) {
    if (!article || typeof article.title !== 'string' || typeof article.summary !== 'string') {
        return null;
    }

    const url = new URL(article.url);
    const isCybernewsLink = url.protocol === 'https:'
        && (url.hostname === 'cybernews.com' || url.hostname.endsWith('.cybernews.com'));
    if (!isCybernewsLink) return null;

    const item = document.createElement('a');
    item.className = 'news-item';
    item.href = url.href;
    item.target = '_blank';
    item.rel = 'noopener noreferrer';

    const title = document.createElement('div');
    title.className = 'news-title';
    title.textContent = article.title;

    const summary = document.createElement('div');
    summary.className = 'news-summary';
    summary.textContent = article.summary;

    const meta = document.createElement('div');
    meta.className = 'news-meta';
    const source = document.createElement('span');
    source.textContent = article.source || 'Cybernews';
    const published = document.createElement('span');
    published.textContent = timeAgo(article.published_at);
    meta.append(source, published);
    item.append(title, summary, meta);
    return item;
}

async function loadNews() {
    const content = document.getElementById('news-content');
    try {
        const response = await fetch('news.json', { cache: 'no-cache' });
        if (!response.ok) throw new Error(`Cybernews feed request failed (${response.status})`);

        const articles = await response.json();
        if (!Array.isArray(articles)) throw new Error('Cybernews feed has an invalid format');
        const items = articles.slice(0, 8).map(createNewsItem).filter(Boolean);
        if (items.length === 0) throw new Error('Cybernews feed has no usable articles');
        content.replaceChildren(...items);
    } catch (error) {
        content.innerHTML = '<div class="empty-state">Feed Cybernews indisponível. Tenta novamente mais tarde.</div>';
        console.error('Unable to load Cybernews feed', error);
    }
}

// ==================== Initialization ====================
function init() {
    document.getElementById('current-date').textContent = getCurrentDate();
    setupViewToggle();

    // Load all widgets
    loadWeather();
    loadStocks();
    loadCalendar();
    loadTasks();
    loadShoppingList();
    loadNews();

    // Refresh weather and stocks every 5 minutes
    setInterval(() => {
        loadWeather();
        loadStocks();
    }, 5 * 60 * 1000);
}

// Allow Enter key to add items
document.getElementById('task-input')?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') addTask();
});

document.getElementById('shopping-input')?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') addShoppingItem();
});

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
