import json
import urllib.request


def resume_ollama_local(graphe: dict, modele: str = "llama3.2:3b") -> str:
    prompt = (
        "Résume en 3 phrases simples en français ces alertes fictives "
        "et propose une priorité défensive :\n"
        + "\n".join(f"- {i}" for i in graphe["indices"])
    )
    corps = json.dumps({"model": modele, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0",
        data=corps,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as rep:
        return json.loads(rep.read().decode("utf-8")).get("response", "").strip()


   
