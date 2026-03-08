document.addEventListener('DOMContentLoaded', () => {

    window.globalName = localStorage.getItem('capyUserName') || "Anonim";

    async function analyze() {
        const input = document.getElementById('userInput');
        const adviceArea = document.getElementById('adviceArea');
        const capyImg = document.getElementById('capyImage');
        const model3d = document.getElementById('capyModel3D');

        const rawText = input.value.trim();
        if (!rawText) return;

        adviceArea.innerText = "Capy düşünüyor...";

        try {
            const res = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: rawText })
            });

            const data = await res.json();
            const cat = data.category;

            const info = {
                fiziksel: { cls: 'filter-yellow', baseMsg: "Tespit: Fiziksel zorbalık." },
                dijital:   { cls: 'filter-blue',   baseMsg: "Tespit: Dijital / Siber zorbalık." },
                sozel:     { cls: 'filter-red',    baseMsg: "Tespit: Sözel zorbalık." }
            }[cat] || { cls: 'filter-red', baseMsg: "Tespit: Sözel zorbalık." };

            if (capyImg) capyImg.className = `footer-img ${info.cls}`;
            if (model3d) model3d.className = `capy-model ${info.cls}`;

            adviceArea.innerText = `${info.baseMsg} ${data.tip} (Güven: ${data.confidence}%)`;

            fetch('/log', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: window.globalName,
                    text: rawText,
                    guessed: cat,
                    confidence: data.confidence
                })
            });

        } catch (err) {
            adviceArea.innerText = "Bir hata oldu, tekrar dene.";
            console.error(err);
        }

        input.value = "";
        input.focus();
    }

    document.getElementById('sendBtn').addEventListener('click', analyze);
    document.getElementById('userInput').addEventListener('keypress', e => {
        if (e.key === 'Enter') analyze();
    });

    document.getElementById('adviceArea').innerText = `Merhaba ${window.globalName}, Capy seni dinliyor. Anlat bakalım...`;
});