/**
 * Content-Cleaner TypeScript Application
 * Learn-Zone choice: TypeScript for type safety and modern development
 */

// API Interfaces
interface CleanRequest {
    text: string;
}

interface CleanResponse {
    clean: string;
}

interface ApiError {
    error: string;
    detail?: string;
}

// UI Types
type MessageType = 'success' | 'error';

/**
 * Type-safe DOM element getter
 */
function getElement<T extends HTMLElement>(id: string): T {
    const element = document.getElementById(id) as T;
    if (!element) {
        throw new Error(`Element with id '${id}' not found`);
    }
    return element;
}

/**
 * Main text cleaning function
 */
async function cleanText(): Promise<void> {
    const token: string = getElement<HTMLInputElement>('token').value.trim();
    const inputText: string = getElement<HTMLTextAreaElement>('input-text').value;
    const cleanBtn: HTMLButtonElement = getElement<HTMLButtonElement>('clean-btn');
    const messageDiv: HTMLDivElement = getElement<HTMLDivElement>('message');
    const statsDiv: HTMLDivElement = getElement<HTMLDivElement>('stats');
    const outputTextarea: HTMLTextAreaElement = getElement<HTMLTextAreaElement>('output-text');

    // Clear previous messages
    messageDiv.innerHTML = '';
    statsDiv.innerHTML = '';
    outputTextarea.value = '';

    // Input validation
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
        const requestData: CleanRequest = { text: inputText };

        const response: Response = await fetch('/clean', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(requestData)
        });

        const data: CleanResponse | ApiError = await response.json();

        if (response.ok) {
            const cleanResponse = data as CleanResponse;
            outputTextarea.value = cleanResponse.clean;
            showMessage('Text erfolgreich bereinigt!', 'success');
            showStats(inputText, cleanResponse.clean);
        } else {
            const errorResponse = data as ApiError;
            showMessage(`Fehler: ${errorResponse.error}`, 'error');
        }

    } catch (error: unknown) {
        const errorMessage = error instanceof Error ? error.message : 'Unbekannter Fehler';
        showMessage(`Netzwerkfehler: ${errorMessage}`, 'error');
    } finally {
        setLoadingState(cleanBtn, false);
    }
}

/**
 * Set button loading state
 */
function setLoadingState(button: HTMLButtonElement, isLoading: boolean): void {
    button.disabled = isLoading;
    button.textContent = isLoading ? 'Bereinige...' : 'Text Bereinigen';
}

/**
 * Display message with type safety
 */
function showMessage(message: string, type: MessageType): void {
    const messageDiv: HTMLDivElement = getElement<HTMLDivElement>('message');
    messageDiv.innerHTML = `<div class="${type}">${message}</div>`;
}

/**
 * Display cleaning statistics
 */
function showStats(original: string, cleaned: string): void {
    const originalLength: number = original.length;
    const cleanedLength: number = cleaned.length;
    const reduction: number = originalLength - cleanedLength;
    const reductionPercent: string = originalLength > 0
        ? ((reduction / originalLength) * 100).toFixed(2)
        : '0';

    const statsDiv: HTMLDivElement = getElement<HTMLDivElement>('stats');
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
function loadSampleData(): void {
    const sampleText: string = `<div style="margin: 10px;">
<p>Hello—world</p><span style="color: red; font-weight: bold;">test</span>
<p></p><p>   </p>
Some--text​with​invisible   spaces
Control chars here
Smart "quotes" and 'apostrophes' everywhere
Multiple———dashes and   spaces
</div>`;

    getElement<HTMLTextAreaElement>('input-text').value = sampleText;
    getElement<HTMLInputElement>('token').value = 'lightweb_challenge_2025';
    showMessage('Beispiel-Daten geladen! Klicken Sie "Text Bereinigen" zum Testen.', 'success');
}

// Make functions globally available
declare global {
    interface Window {
        cleanText: () => Promise<void>;
        loadSampleData: () => void;
    }
}

window.cleanText = cleanText;
window.loadSampleData = loadSampleData;

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
    const inputTextarea = document.getElementById('input-text');
    inputTextarea?.addEventListener('keydown', (e: KeyboardEvent): void => {
        if (e.ctrlKey && e.key === 'Enter') {
            cleanText();
        }
    });
});
