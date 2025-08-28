/**
 * Content-Cleaner TypeScript Application (Compiled to JavaScript)
 * Learn-Zone choice: TypeScript patterns for type safety and modern development
 */

/**
 * Type-safe DOM element getter
 * @template T
 * @param {string} id
 * @returns {T}
 */
function getElement(id) {
    const element = document.getElementById(id);
    if (!element) {
        throw new Error(`Element with id '${id}' not found`);
    }
    return element;
}

/**
 * Main text cleaning function
 * @returns {Promise<void>}
 */
async function cleanText() {
    const token = getElement('token').value.trim();
    const inputText = getElement('input-text').value;
    const cleanBtn = getElement('clean-btn');
    const messageDiv = getElement('message');
    const statsDiv = getElement('stats');
    const outputTextarea = getElement('output-text');

    // Clear previous messages
    messageDiv.innerHTML = '';
    statsDiv.innerHTML = '';
    outputTextarea.value = '';

    // Input validation with early returns
    if (!token) {
        showMessage('Bitte API Token eingeben.', 'error');
        return;
    }

    if (!inputText.trim()) {
        showMessage('Bitte Text zum Bereinigen eingeben.', 'error');
        return;
    }

    // UI state management
    setLoadingState(cleanBtn, true);

    try {
        /** @type {{text: string}} */
        const requestData = { text: inputText };

        const response = await fetch('/clean', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (response.ok) {
            outputTextarea.value = data.clean;
            showMessage('Text erfolgreich bereinigt!', 'success');
            showStats(inputText, data.clean);
        } else {
            showMessage(`Fehler: ${data.error}`, 'error');
        }

    } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unbekannter Fehler';
        showMessage(`Netzwerkfehler: ${errorMessage}`, 'error');
    } finally {
        setLoadingState(cleanBtn, false);
    }
}

/**
 * Set loading state with type safety
 * @param {HTMLButtonElement} button
 * @param {boolean} isLoading
 */
function setLoadingState(button, isLoading) {
    button.disabled = isLoading;
    button.textContent = isLoading ? 'Bereinige...' : 'Text Bereinigen';
}

/**
 * Display message with type safety
 * @param {string} message
 * @param {'success'|'error'} type
 */
function showMessage(message, type) {
    const messageDiv = getElement('message');
    messageDiv.innerHTML = `<div class="${type}">${message}</div>`;
}

/**
 * Display cleaning statistics with proper typing
 * @param {string} original
 * @param {string} cleaned
 */
function showStats(original, cleaned) {
    const originalLength = original.length;
    const cleanedLength = cleaned.length;
    const reduction = originalLength - cleanedLength;
    const reductionPercent = originalLength > 0
        ? ((reduction / originalLength) * 100).toFixed(2)
        : '0';

    const statsDiv = getElement('stats');
    statsDiv.innerHTML = `
        <div class="stats">
            <strong>Statistiken:</strong><br>
            Original: ${originalLength} Zeichen<br>
            Bereinigt: ${cleanedLength} Zeichen<br>
            Entfernt: ${reduction} Zeichen (${reductionPercent}%)
        </div>
    `;
}

/**
 * Load sample data for testing
 */
function loadSampleData() {
    const sampleText = `<div style="margin: 10px;">
<p>Hello—world</p><span style="color: red; font-weight: bold;">test</span>
<p></p><p>   </p>
Some--text​with​invisible   spaces
Control chars here
Smart "quotes" and 'apostrophes' everywhere
Multiple———dashes and   spaces
</div>`;

    getElement('input-text').value = sampleText;
    getElement('token').value = 'lightweb_challenge_2025';
    showMessage('Beispiel-Daten geladen! Klicken Sie "Text Bereinigen" zum Testen.', 'success');
}

// Make functions globally available for HTML onclick handlers
window.cleanText = cleanText;
window.loadSampleData = loadSampleData;

// Modern event handling with TypeScript-style patterns
document.addEventListener('DOMContentLoaded', () => {
    const inputTextarea = document.getElementById('input-text');
    if (inputTextarea) {
        inputTextarea.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                cleanText();
            }
        });
    }
});
