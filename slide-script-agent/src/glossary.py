import re

DEFAULT_GLOSSARY = {
    "reinforcement learning": "A machine learning method where an agent learns by trial and error using rewards.",
    "latency": "The time delay between sending a request and receiving a response.",
    "throughput": "The amount of data successfully transferred in a given time.",
    "anomaly": "An unusual pattern or behavior that differs from the normal baseline.",
    "q-learning": "A basic reinforcement learning algorithm that learns the value of actions in each state.",
    "telemetry": "Automated collection and transmission of system metrics and logs for monitoring.",
    "kubernetes": "An open-source system for automating deployment and scaling of containerized apps.",
    "terraform": "An Infrastructure-as-Code tool for building and managing cloud resources with code.",
}

def extract_glossary(text: str, extra: dict[str, str] | None = None) -> list[tuple[str, str]]:
    terms = {**DEFAULT_GLOSSARY, **(extra or {})}
    lower = text.lower()
    found = []
    for term, meaning in terms.items():
        if re.search(rf"\b{re.escape(term)}\b", lower):
            found.append((term, meaning))
    return found
