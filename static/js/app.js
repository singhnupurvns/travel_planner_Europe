// Global App State
let appData = null;
let currentMap = null;
let mapMarkers = [];
let weatherState = 'warm'; // default: warm, cold, rain
let voiceOutputEnabled = false;

// DOM Elements
const form = document.getElementById('travel-planner-form');
const btnGenerate = document.getElementById('btn-generate-plan');
const welcomeView = document.getElementById('welcome-view');
const dashboardView = document.getElementById('dashboard-content-view');
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// Form inputs
const destInput = document.getElementById('destination-city');
const residingInput = document.getElementById('residing-country');
const durationInput = document.getElementById('travel-duration');
const budgetInput = document.getElementById('budget-level');
const sightsInput = document.getElementById('places-preference');
const voiceModeInput = document.getElementById('voice-chat-mode');
const langInput = document.getElementById('language-preference');

// Dashboard Elements
const destTitle = document.getElementById('dest-banner-title');
const destSubtitle = document.getElementById('dest-banner-subtitle');
const destCurrency = document.getElementById('dest-banner-currency');

// Assistant Elements
const chatMessagesContainer = document.getElementById('chat-messages-container');
const chatUserInput = document.getElementById('chat-user-input');
const btnChatSend = document.getElementById('btn-chat-send');
const btnMicInput = document.getElementById('btn-mic-input');
const btnToggleSpeech = document.getElementById('btn-toggle-speech');
const voiceIndicator = document.getElementById('voice-indicator');

// 1. Tab Navigation Logic
tabButtons.forEach(button => {
    button.addEventListener('click', () => {
        const tabId = button.getAttribute('data-tab');
        
        // Update active classes on buttons
        tabButtons.forEach(btn => btn.classList.remove('active'));
        button.classList.add('active');
        
        // Update active classes on sections
        tabContents.forEach(content => content.classList.remove('active'));
        document.getElementById(tabId).classList.add('active');
        
        // Leaflet map refresh hack if guide tab is clicked
        if (tabId === 'guide-tab' && currentMap) {
            setTimeout(() => {
                currentMap.invalidateSize();
            }, 100);
        }
    });
});

// 2. Submit Plan Form
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    // UI Loading state
    btnGenerate.disabled = true;
    btnGenerate.innerHTML = 'Computing EuroPass... ⏳';
    
    const payload = {
        destination: destInput.value,
        residing: residingInput.value,
        days: durationInput.value,
        budget: budgetInput.value,
        sights: sightsInput.value,
        language: langInput.value
    };
    
    try {
        const response = await fetch('/api/plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        if (!response.ok) throw new Error('API request failed');
        
        appData = await response.json();
        
        // Render all tabs
        renderDashboard(appData);
        
        // Setup initial voice assistant greeting
        voiceOutputEnabled = (voiceModeInput.value === 'voice');
        updateSpeechToggleButtonUI();
        initAssistantGreeting(appData.city, langInput.value);
        
        // Show dashboard views
        welcomeView.style.display = 'none';
        dashboardView.style.display = 'block';
        
        // Refresh map sizing
        if (currentMap) {
            setTimeout(() => {
                currentMap.invalidateSize();
            }, 200);
        }
        
    } catch (err) {
        console.error(err);
        alert('Failed to generate trip plan. Please ensure the backend is running.');
    } finally {
        btnGenerate.disabled = false;
        btnGenerate.innerHTML = '<span>Generate EuroPass Plan</span> 🚀';
    }
});

// 3. Render Dashboard Tabs
function renderDashboard(data) {
    // Set Header
    destTitle.innerText = data.city;
    destSubtitle.innerText = data.country;
    destCurrency.innerText = `${data.currency} (${data.currency_symbol})`;
    
    // Tab 1: Map and Guide
    initMap(data.lat, data.lon, data.city, data.accommodations, data.food_drink);
    renderGuideListings(data.accommodations, data.food_drink);
    renderFamousFoods(data.famous_foods);
    
    // Tab 2: Sightseeing
    renderSightseeing(data.sights);
    
    // Tab 3: Weather (Trigger live fetching)
    fetchWeather(data.lat, data.lon);
    
    // Tab 4: Public Transit
    renderTransit(data.local_transit);
    
    // Tab 5: Finances
    renderFinance(data);
}

// 4. Map & Listings Rendering
function initMap(lat, lon, city, hotels, foods) {
    // Avoid double initialization
    if (currentMap !== null) {
        currentMap.remove();
        currentMap = null;
    }
    mapMarkers = [];
    
    currentMap = L.map('map-container').setView([lat, lon], 13);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap'
    }).addTo(currentMap);
    
    // Center point marker (City Center)
    const centerMarker = L.marker([lat, lon]).addTo(currentMap)
        .bindPopup(`<strong>${city} City Center</strong>`)
        .openPopup();
    mapMarkers.push(centerMarker);
    
    // Add Accommodation Markers
    hotels.forEach((h, index) => {
        const marker = L.marker([h.lat, h.lon]).addTo(currentMap)
            .bindPopup(`
                <div class="map-popup-type">${h.type}</div>
                <div class="map-popup-title">${h.name}</div>
                <div class="map-popup-desc">${h.desc} <br><strong>Price:</strong> ${h.price}</div>
            `);
        h.mapIndex = mapMarkers.length;
        mapMarkers.push(marker);
    });
    
    // Add Food Markers
    foods.forEach((f, index) => {
        const marker = L.marker([f.lat, f.lon]).addTo(currentMap)
            .bindPopup(`
                <div class="map-popup-type">${f.type}</div>
                <div class="map-popup-title">${f.name}</div>
                <div class="map-popup-desc">${f.desc} <br><strong>Price Index:</strong> ${f.price}</div>
            `);
        f.mapIndex = mapMarkers.length;
        mapMarkers.push(marker);
    });
}

function renderGuideListings(hotels, foods) {
    const hotelsContainer = document.getElementById('hotels-list');
    const foodContainer = document.getElementById('food-list');
    
    hotelsContainer.innerHTML = '';
    foodContainer.innerHTML = '';
    
    const getBudgetBadge = (level) => {
        if (level === 'high') return '<span class="ticket-badge" style="background:rgba(244,63,94,0.15); border-color:var(--color-accent); color:var(--color-accent); font-size:10px; padding:2px 6px; position:static;">Luxury 👑</span>';
        if (level === 'medium') return '<span class="ticket-badge" style="background:rgba(6,182,212,0.15); border-color:var(--color-secondary); color:var(--color-secondary); font-size:10px; padding:2px 6px; position:static;">Moderate 💎</span>';
        return '<span class="ticket-badge" style="background:rgba(16,185,129,0.15); border-color:var(--color-success); color:var(--color-success); font-size:10px; padding:2px 6px; position:static;">Budget 🏷️</span>';
    };
    
    hotels.forEach(h => {
        const card = document.createElement('div');
        card.className = 'guide-card';
        card.innerHTML = `
            <div class="guide-card-header" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                <span class="guide-card-name">${h.name} <small style="color:var(--text-muted); font-weight:normal; font-size:11px;">(${h.type})</small></span>
                <div style="display:flex; gap:6px; align-items:center;">
                    ${getBudgetBadge(h.budget_level)}
                    <span class="guide-card-price">${h.price}</span>
                </div>
            </div>
            <div class="guide-card-desc" style="margin-top:6px;">${h.desc}</div>
        `;
        card.addEventListener('click', () => {
            const marker = mapMarkers[h.mapIndex];
            if (marker && currentMap) {
                currentMap.flyTo(marker.getLatLng(), 15);
                marker.openPopup();
            }
        });
        hotelsContainer.appendChild(card);
    });
    
    foods.forEach(f => {
        const card = document.createElement('div');
        card.className = 'guide-card';
        card.innerHTML = `
            <div class="guide-card-header" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                <span class="guide-card-name">${f.name} <small style="color:var(--text-muted); font-weight:normal; font-size:11px;">(${f.type})</small></span>
                <div style="display:flex; gap:6px; align-items:center;">
                    ${getBudgetBadge(f.budget_level)}
                    <span class="guide-card-price" style="color:var(--color-secondary); font-weight:bold;">${f.price}</span>
                </div>
            </div>
            <div class="guide-card-desc" style="margin-top:6px;">${f.desc}</div>
        `;
        card.addEventListener('click', () => {
            const marker = mapMarkers[f.mapIndex];
            if (marker && currentMap) {
                currentMap.flyTo(marker.getLatLng(), 15);
                marker.openPopup();
            }
        });
        foodContainer.appendChild(card);
    });
}

// 5. Sightseeing Rendering
function renderSightseeing(sights) {
    const sightsContainer = document.getElementById('sightseeing-list-container');
    sightsContainer.innerHTML = '';
    
    const preference = sightsInput.value; // all, historical, amusement
    let list = [];
    
    if (preference === 'all') {
        const hist = (sights.historical || []).map(s => ({...s, category: 'historical'}));
        const amuse = (sights.amusement || []).map(s => ({...s, category: 'amusement'}));
        list = [...hist, ...amuse];
    } else if (preference === 'historical') {
        list = (sights.historical || []).map(s => ({...s, category: 'historical'}));
    } else {
        list = (sights.amusement || []).map(s => ({...s, category: 'amusement'}));
    }
    
    if (list.length === 0) {
        sightsContainer.innerHTML = '<p>No sightseeing records matching selection.</p>';
        return;
    }
    
    list.forEach((s, index) => {
        const row = document.createElement('div');
        row.className = 'sight-row';
        
        const categoryLabel = s.category === 'historical' ? 'Historical Landmark 🏛️' : 'Amusement Park / Modern Sights 🎢';
        
        row.innerHTML = `
            <div class="sight-header" id="sight-hdr-${index}">
                <div class="sight-title-container">
                    <div class="sight-marker-num">${index + 1}</div>
                    <div>
                        <div class="sight-name-main">${s.name}</div>
                        <small style="color:var(--text-muted); font-size:11px;">${categoryLabel}</small>
                    </div>
                </div>
                <button class="sight-btn-map" id="btn-sight-map-${index}">
                    📍 View on Map
                </button>
            </div>
            <div class="sight-history" id="sight-hist-${index}">
                <strong>Information:</strong> <br>
                ${s.desc}
            </div>
        `;
        
        // Add marker if it doesn't exist
        if (s.mapIndex === undefined) {
            const sightMarker = L.marker([s.lat, s.lon]).addTo(currentMap)
                .bindPopup(`
                    <div class="map-popup-type">${categoryLabel}</div>
                    <div class="map-popup-title">${s.name}</div>
                    <div class="map-popup-desc">Click Sightseeing tab to view details.</div>
                `);
            s.mapIndex = mapMarkers.length;
            mapMarkers.push(sightMarker);
        }
        
        // Accordion click toggle
        const header = row.querySelector('.sight-header');
        header.addEventListener('click', (e) => {
            if (e.target.classList.contains('sight-btn-map') || e.target.closest('.sight-btn-map')) return;
            const historyDiv = row.querySelector('.sight-history');
            const isVisible = historyDiv.style.display !== 'none';
            historyDiv.style.display = isVisible ? 'none' : 'block';
        });
        
        // Map locator button
        const mapBtn = row.querySelector('.sight-btn-map');
        mapBtn.addEventListener('click', () => {
            const guideTabBtn = document.getElementById('btn-tab-guide');
            guideTabBtn.click();
            
            const marker = mapMarkers[s.mapIndex];
            if (marker && currentMap) {
                currentMap.flyTo(marker.getLatLng(), 15);
                marker.openPopup();
            }
        });
        
        sightsContainer.appendChild(row);
    });
}

function renderFamousFoods(famousFoods) {
    const listContainer = document.getElementById('famous-foods-list');
    listContainer.innerHTML = '';
    
    if (!famousFoods || famousFoods.length === 0) {
        listContainer.innerHTML = '<li>No food specialities available.</li>';
        return;
    }
    
    famousFoods.forEach(food => {
        const li = document.createElement('li');
        li.style.marginBottom = '8px';
        li.innerHTML = `<strong>${food.name}:</strong> ${food.desc}`;
        listContainer.appendChild(li);
    });
}

// 6. Weather Integration & Clothing Pack Logic
async function fetchWeather(lat, lon) {
    const tempEl = document.getElementById('weather-display-temp');
    const descEl = document.getElementById('weather-display-desc');
    const iconEl = document.getElementById('weather-display-icon');
    const windEl = document.getElementById('weather-wind');
    const humidityEl = document.getElementById('weather-humidity');
    
    tempEl.innerText = '--°C';
    descEl.innerText = 'Fetching live report...';
    
    try {
        const response = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation`);
        if (!response.ok) throw new Error('Weather API failed');
        
        const res = await response.json();
        const cur = res.current;
        
        const temp = Math.round(cur.temperature_2m);
        const wind = Math.round(cur.wind_speed_10m);
        const humidity = cur.relative_humidity_2m;
        const code = cur.weather_code;
        const rain = cur.precipitation;
        
        // Convert WMO weather codes to emojis & text
        let conditionText = 'Clear skies';
        let conditionIcon = '☀️';
        weatherState = 'warm';
        
        if (code === 0) { conditionText = 'Clear Sky'; conditionIcon = '☀️'; }
        else if (code >= 1 && code <= 3) { conditionText = 'Partly Cloudy'; conditionIcon = '⛅'; }
        else if (code >= 45 && code <= 48) { conditionText = 'Foggy'; conditionIcon = '🌫️'; }
        else if (code >= 51 && code <= 67 || code >= 80 && code <= 82) { 
            conditionText = 'Rainy'; 
            conditionIcon = '🌧️'; 
            weatherState = 'rain';
        }
        else if (code >= 71 && code <= 77 || code >= 85 && code <= 86) { 
            conditionText = 'Snowy'; 
            conditionIcon = '❄️'; 
            weatherState = 'cold';
        }
        else if (code >= 95 && code <= 99) { 
            conditionText = 'Thunderstorm'; 
            conditionIcon = '⛈️'; 
            weatherState = 'rain';
        }
        
        if (temp < 10) {
            weatherState = 'cold';
        }
        
        // Update DOM
        tempEl.innerText = `${temp}°C`;
        descEl.innerText = conditionText;
        iconEl.innerText = conditionIcon;
        windEl.innerText = `${wind} km/h`;
        humidityEl.innerText = `${humidity}%`;
        
        // Generate clothes list
        generatePackingList(temp, rain);
        
    } catch (err) {
        console.error(err);
        tempEl.innerText = 'N/A';
        descEl.innerText = 'Offline/Failed';
        iconEl.innerText = '⚠️';
        generatePackingList(15, 0); // fallback default
    }
}

function generatePackingList(temp, rain) {
    const listContainer = document.getElementById('packing-checklist-container');
    listContainer.innerHTML = '';
    
    let items = [];
    
    // Clothing rules based on temperature
    if (temp < 10) {
        items = [
            "Thermal base layers (tops & bottoms)",
            "Heavy insulated winter coat",
            "Warm woolen sweaters or fleeces",
            "Thick gloves, woolen scarf & beanie",
            "Sturdy, waterproof walking boots",
            "Warm wool socks (extra pairs)"
        ];
    } else if (temp >= 10 && temp <= 20) {
        items = [
            "Light jacket, trench coat, or denim jacket",
            "Layering cardigans or light sweaters",
            "Comfortable sneakers or walking flats",
            "Long pants, chinos, or jeans",
            "Long sleeve shirts & cotton tees"
        ];
    } else {
        items = [
            "Breathable light cotton T-shirts & tops",
            "Shorts, skirts, or light linen pants",
            "Sunglasses & wide-brim sun hat",
            "Suntan lotion / Sunscreen (SPF 50)",
            "Comfortable sandals or light sneakers"
        ];
    }
    
    // Wet weather rules
    if (rain > 0) {
        items.push("Compact windproof umbrella");
        items.push("Waterproof rain shell / poncho");
    }
    
    // Core essentials always recommended
    items.push("Universal Type-C / Europlug adaptors");
    items.push("Refillable leakproof water bottle");
    items.push("Physical passport & medical travel documents");
    
    items.forEach((item, index) => {
        const div = document.createElement('div');
        div.className = 'packing-item';
        div.innerHTML = `
            <input type="checkbox" id="pack-chk-${index}">
            <label class="packing-item-text" for="pack-chk-${index}">${item}</label>
        `;
        listContainer.appendChild(div);
    });
}

// 7. Transit Fares
function renderTransit(transit) {
    const container = document.getElementById('transit-tickets-container');
    document.getElementById('transit-system-title').innerText = `${transit.system_name} Guide`;
    
    container.innerHTML = `
        <div class="transit-ticket-card">
            <span class="ticket-badge">1 Person</span>
            <div class="ticket-title">Single Ticket</div>
            <div class="ticket-price" id="transit-fare-single">${transit.single_ticket.split(' (')[0]}</div>
            <div class="ticket-desc">${transit.single_ticket}</div>
        </div>
        <div class="transit-ticket-card">
            <span class="ticket-badge">2 Persons</span>
            <div class="ticket-title">Double Tickets</div>
            <div class="ticket-price" id="transit-fare-double">${transit.two_person_ticket.split(' (')[0]}</div>
            <div class="ticket-desc">${transit.two_person_ticket}</div>
        </div>
        <div class="transit-ticket-card">
            <span class="ticket-badge">Family / Group</span>
            <div class="ticket-title">Family / Travel Pass</div>
            <div class="ticket-price" id="transit-fare-family">${transit.family_pass.split(' (')[0]}</div>
            <div class="ticket-desc">${transit.family_pass}</div>
        </div>
        <div class="transit-ticket-card">
            <span class="ticket-badge">Kids</span>
            <div class="ticket-title">Children Fare</div>
            <div class="ticket-price" id="transit-fare-kids">${transit.kids_ticket.split(' (')[0]}</div>
            <div class="ticket-desc">${transit.kids_ticket}</div>
        </div>
    `;
    
    document.getElementById('transit-main-info-text').innerHTML = `
        <strong>Metro/Local train system:</strong> ${transit.transit_pass_info}
    `;
}

// 8. Finance Breakdown & Card vs Cash Rules
function renderFinance(data) {
    const cashLocal = document.getElementById('cash-value-local');
    const cashEur = document.getElementById('cash-value-eur');
    const cashDays = document.getElementById('cash-days-count');
    const exRate = document.getElementById('finance-exchange-rate');
    const badge = document.getElementById('payment-badge');
    const details = document.getElementById('currency-pref-details');
    
    cashLocal.innerText = `${data.cash_recommendation.total_local.toLocaleString()} ${data.currency_symbol}`;
    cashEur.innerText = `€${data.cash_recommendation.total_eur.toLocaleString()}`;
    cashDays.innerText = durationInput.value;
    
    const rateInverse = (1 / data.exchange_rate_to_eur).toFixed(2);
    exRate.innerText = `Exchange Rate: 1 EUR = ${rateInverse} ${data.currency}`;
    
    if (data.card_preferred) {
        badge.innerText = 'Card Preferred';
        badge.className = 'pref-indicator-badge pref-card-accepted';
    } else {
        badge.innerText = 'Cash Recommended';
        badge.className = 'pref-indicator-badge pref-cash-preferred';
    }
    
    details.innerHTML = `
        <strong>Local Payment Culture:</strong> ${data.card_info} <br><br>
        <strong>Daily cash safety reserve:</strong> We calculate a basic allowance of €${data.cash_recommendation.daily_eur} (approx. ${Math.round(data.cash_recommendation.daily_eur / data.exchange_rate_to_eur)} ${data.currency}) per day based on your selected <strong>${budgetInput.value} budget</strong> tier.
    `;
}

// 9. AI Assistant Chat and Voice Synthesizer
async function initAssistantGreeting(city, language) {
    chatMessagesContainer.innerHTML = '';
    
    try {
        const response = await fetch('/api/assistant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                destination: destInput.value,
                language: language,
                query: '',
                weather: weatherState
            })
        });
        
        const res = await response.json();
        addChatMessage(res.reply, 'bot');
        speakText(res.reply, language);
        
    } catch (err) {
        console.error(err);
        addChatMessage("Welcome! Ask me any questions about your upcoming trip.", 'bot');
    }
}

async function sendChatMessage(queryText) {
    if (!queryText.trim()) return;
    
    addChatMessage(queryText, 'user');
    chatUserInput.value = '';
    
    // Add typing placeholder
    const typingBubble = document.createElement('div');
    typingBubble.className = 'chat-message bot';
    typingBubble.innerText = 'Thinking... 💭';
    chatMessagesContainer.appendChild(typingBubble);
    chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight;
    
    try {
        const response = await fetch('/api/assistant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                destination: destInput.value,
                language: langInput.value,
                query: queryText,
                weather: weatherState
            })
        });
        
        const res = await response.json();
        typingBubble.remove();
        
        addChatMessage(res.reply, 'bot');
        speakText(res.reply, langInput.value);
        
    } catch (err) {
        typingBubble.remove();
        console.error(err);
        addChatMessage("Sorry, I could not contact the server assistant.", 'bot');
    }
}

function addChatMessage(text, sender) {
    const bubble = document.createElement('div');
    bubble.className = `chat-message ${sender}`;
    
    if (sender === 'bot') {
        bubble.innerHTML = `
            <div>${text}</div>
            <button class="chat-voice-btn-inline" onclick="speakText('${text.replace(/'/g, "\\'")}', '${langInput.value}')">
                🔊 Speak Out Loud
            </button>
        `;
    } else {
        bubble.innerText = text;
    }
    
    chatMessagesContainer.appendChild(bubble);
    chatMessagesContainer.scrollTop = chatMessagesContainer.scrollHeight;
}

// 10. Web Speech Synthesizer (Text-to-Speech)
function speakText(text, language) {
    if (!voiceOutputEnabled) return;
    
    // Stop any speaking audio
    window.speechSynthesis.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    
    // Map language preferences to voice locales
    const locales = {
        'english': 'en-US',
        'hindi': 'hi-IN',
        'dansk': 'da-DK',
        'swedish': 'sv-SE',
        'german': 'de-DE',
        'spanish': 'es-ES',
        'french': 'fr-FR'
    };
    
    const selectedLocale = locales[language.toLowerCase()] || 'en-US';
    utterance.lang = selectedLocale;
    
    // Try to find a voice that matches the locale
    const voices = window.speechSynthesis.getVoices();
    const voice = voices.find(v => v.lang.startsWith(selectedLocale));
    if (voice) {
        utterance.voice = voice;
    }
    
    window.speechSynthesis.speak(utterance);
}

// Populate voices once loaded (sometimes asynchronous)
window.speechSynthesis.onvoiceschanged = () => {
    // Voices list is loaded
};

// 11. Speech Toggle Button
btnToggleSpeech.addEventListener('click', () => {
    voiceOutputEnabled = !voiceOutputEnabled;
    updateSpeechToggleButtonUI();
    
    if (voiceOutputEnabled) {
        // Read out the last bot message
        const messages = chatMessagesContainer.querySelectorAll('.chat-message.bot div');
        if (messages.length > 0) {
            const lastMsg = messages[messages.length - 1].innerText;
            speakText(lastMsg, langInput.value);
        }
    } else {
        window.speechSynthesis.cancel();
    }
});

function updateSpeechToggleButtonUI() {
    if (voiceOutputEnabled) {
        btnToggleSpeech.classList.add('active');
        btnToggleSpeech.innerText = '🔊 ON';
        btnToggleSpeech.style.borderColor = 'var(--color-primary)';
    } else {
        btnToggleSpeech.classList.remove('active');
        btnToggleSpeech.innerText = '🔇 OFF';
        btnToggleSpeech.style.borderColor = 'var(--border-glass)';
    }
}

// 12. Web Speech Recognition (Microphone Voice Input)
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    
    btnMicInput.addEventListener('click', () => {
        // Set recognition language
        const locales = {
            'english': 'en-US',
            'hindi': 'hi-IN',
            'dansk': 'da-DK',
            'swedish': 'sv-SE',
            'german': 'de-DE',
            'spanish': 'es-ES',
            'french': 'fr-FR'
        };
        
        recognition.lang = locales[langInput.value.toLowerCase()] || 'en-US';
        
        try {
            recognition.start();
            voiceIndicator.style.display = 'flex';
            btnMicInput.classList.add('active');
        } catch (err) {
            console.error('Recognition error or already running', err);
        }
    });
    
    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        chatUserInput.value = transcript;
        sendChatMessage(transcript);
    };
    
    recognition.onspeechend = () => {
        recognition.stop();
        voiceIndicator.style.display = 'none';
        btnMicInput.classList.remove('active');
    };
    
    recognition.onerror = (event) => {
        console.error('Speech recognition error', event.error);
        voiceIndicator.style.display = 'none';
        btnMicInput.classList.remove('active');
        alert('Microphone input failed. Please ensure mic access is allowed in browser settings.');
    };
} else {
    // Speech Recognition not supported in current browser
    btnMicInput.style.display = 'none';
    console.warn('Web Speech Recognition API is not supported in this browser.');
}

// 13. Event Listeners for chat submission
btnChatSend.addEventListener('click', () => {
    sendChatMessage(chatUserInput.value);
});

chatUserInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendChatMessage(chatUserInput.value);
    }
});
