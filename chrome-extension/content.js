
if (!Element.prototype.closest) {
    Element.prototype.closest = function (cssSelector) {
        let el = this;
        while (el) {
            if (el.matches(cssSelector)) return el;
            el = el.parentElement;
        }
        return null;
    };
}

const COMMENT_SELECTOR = '[slot="comment"], div.reply_text';
let mode = 'single'; 


async function analyzeText(text) {
    try {
        const response = await fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text })
        });
        return await response.json();
    } catch (err) {
        console.error("Ошибка API:", err);
        return { sentiment: "error", color: "#cccccc", text_color: "#000000" };
    }
}

// пакетный анализ 
async function analyzeAllComments() {
    const comments = document.querySelectorAll(COMMENT_SELECTOR);
    const texts = [];
    const commentElements = [];

    for (const commentEl of comments) {
        const text = commentEl.innerText.trim();
        if (!text || text.length < 3) continue;

        if (!commentEl.dataset.originalBg) {
            commentEl.dataset.originalBg = getComputedStyle(commentEl).backgroundColor;
        }
        if (!commentEl.dataset.originalColor) {
            commentEl.dataset.originalColor = getComputedStyle(commentEl).color;
        }

        texts.push(text);
        commentElements.push(commentEl);
    }
    if (texts.length === 0) return;

    try {
        const body = JSON.stringify({ texts: texts });
        console.log("Отправляемые данные:", body);

        const response = await fetch("http://127.0.0.1:5000/analyze_batch", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: body  
        });
        
        const results = await response.json();

        results.forEach((result, index) => {
            const commentEl = commentElements[index];
            commentEl.style.backgroundColor = result.color || "#e0e0e0";
            commentEl.style.color = result.text_color || "#000000";
            commentEl.dataset.analysisResult = JSON.stringify(result);
        });
    } catch (err) {
        console.error("Ошибка при пакетном анализе комментариев:", err);
    }
}

// стиль тултипа
const tooltip = document.createElement('div');
tooltip.style.position = 'fixed';
tooltip.style.top = '0';
tooltip.style.left = '0';
tooltip.style.backgroundColor = 'rgba(0,0,0,0.6)';
tooltip.style.backdropFilter = 'blur(10px)';
tooltip.style.color = '#fff';
tooltip.style.padding = '12px 16px';
tooltip.style.borderRadius = '8px';
tooltip.style.fontSize = '14px';
tooltip.style.zIndex = '99999';
tooltip.style.boxShadow = '0 4px 12px rgba(0,0,0,0.2)';
tooltip.style.display = 'none';
tooltip.style.maxWidth = '250px';
tooltip.style.wordWrap = 'break-word';
document.body.appendChild(tooltip);

function showTooltip(x, y, sentiment) {
    tooltip.textContent = `Настроение: ${sentiment}`;
    tooltip.style.left = `${x + 10}px`;
    tooltip.style.top = `${y + 10}px`;
    tooltip.style.display = 'block';

    clearTimeout(window.tooltipTimeout);
    window.tooltipTimeout = setTimeout(() => {
        tooltip.style.display = 'none';
    }, 3000);
}

function hideTooltip() {
    tooltip.style.display = 'none';
}

// Обработка наведения курсора
document.addEventListener('mouseover', async (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;

    const commentEl = target.closest(COMMENT_SELECTOR);
    if (!commentEl) return;

    if (!commentEl.dataset.originalBg) {
        commentEl.dataset.originalBg = getComputedStyle(commentEl).backgroundColor;
    }
    if (!commentEl.dataset.originalColor) {
        commentEl.dataset.originalColor = getComputedStyle(commentEl).color;
    }

    //  тултип
    if (commentEl.dataset.analysisResult) {
        const result = JSON.parse(commentEl.dataset.analysisResult);
        showTooltip(event.clientX, event.clientY, result.sentiment);
        if (mode === 'all') return;
    }

    // анализ при наведении
    const text = commentEl.innerText.trim();
    if (!text || text.length < 3) return;

    showTooltip(event.clientX, event.clientY, 'Анализирую...');

    try {
        const result = await analyzeText(text);
        commentEl.dataset.analysisResult = JSON.stringify(result);

        if (mode === 'single') {
            commentEl.style.backgroundColor = result.color || "#e0e0e0";
            commentEl.style.color = result.text_color || "#000000";
        }
        showTooltip(event.clientX, event.clientY, result.sentiment);
    } catch (err) {
        console.error("Ошибка API:", err);
        showTooltip(event.clientX, event.clientY, 'Ошибка анализа');
    }
});

// обработка курсора
document.addEventListener('mouseout', (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;

    const commentEl = target.closest(COMMENT_SELECTOR);
    if (!commentEl || !commentEl.dataset.originalBg || !commentEl.dataset.originalColor) return;

    if (mode === 'all') {
        hideTooltip();
        return;
    }

    commentEl.style.backgroundColor = commentEl.dataset.originalBg;
    commentEl.style.color = commentEl.dataset.originalColor;
    hideTooltip();
});


const switchBtn = document.createElement("button");
switchBtn.textContent = "Переключить режим";
switchBtn.onclick = () => toggleMode();

switchBtn.style.cssText = `
    position: fixed !important;
    top: 20px !important;
    right: 20px !important;
    z-index: 2147483647 !important;
    padding: 8px 12px !important;
    background: #444 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    cursor: pointer !important;
    font-size: 14px !important;
    font-family: sans-serif !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.3) !important;
`;
//  переключение режима
function toggleMode() {
    const wasAllMode = mode === 'all';
    mode = mode === 'single' ? 'all' : 'single';
    switchBtn.textContent = `Режим: ${mode === 'single' ? 'По одному' : 'Все'}`;
    
      if (mode === 'all') {
        analyzeAllComments();
    } else if (wasAllMode) {
        const comments = document.querySelectorAll(COMMENT_SELECTOR);
        comments.forEach(commentEl => {
            if (commentEl.dataset.originalBg && commentEl.dataset.originalColor) {
                commentEl.style.backgroundColor = commentEl.dataset.originalBg;
                commentEl.style.color = commentEl.dataset.originalColor;
            }
        });
    }
}

// текст кнопки
switchBtn.textContent = `Режим: ${mode === 'single' ? 'По одному' : 'Все'}`;
document.body.appendChild(switchBtn);


// плавная анимация
const style = document.createElement('style');
style.textContent = `
    [slot="comment"], div.reply_text {
        transition: background-color 0.4s ease, color 0.4s ease;
    }
`;
document.head.appendChild(style);
