GROUPS = {
    "🧠 Persone e relazioni": ["Psicologia", "Genitorialità", "Socialità"],
    "💻 Tecnologia": ["AI e Claude Coding", "Elettronica", "Hacking", "Hardware", "Stampa 3D"],
    "🏠 Casa e vita pratica": ["Lavori casa", "Auto", "Ricette"],
    "💰 Finanza e lavoro": ["Finanza", "Affitti", "Lavoro"],
    "🎮 Cultura e svago": ["Games", "GTA 6", "Divertenti", "Libri", "Film e serie"],
    "🌍 Viaggi e luoghi": ["Viaggi", "Luoghi"],
    "🚀 Crescita personale": ["Allenamento", "Lingue", "Idee", "Ispirazione"],
    "📦 Altro": ["Altro"],
}
PARENT = {sub: group for group, subs in GROUPS.items() for sub in subs}
MACRO = "Macro categoria"
SUB = "Sottocategoria"
