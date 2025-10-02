import csv
import random
from pathlib import Path
from typing import Dict, List
import numpy as np

from recom.backend.recommendations.kg import load_kg_edges
from recom.backend.routes.feedback_store import get_user_feedback
from recom.backend.routes.history_store import get_recommendation_history
from recom.backend.dcl.utils import load_activity_embeddings, cosine_similarity

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

def load_activities():
    with open(DATA_DIR / "activities.csv", newline='') as f:
        return list(csv.DictReader(f))

def format_rationale(raw_str: str) -> str:
    phrases = []
    for part in raw_str.split("; "):
        if "HAS_MODALITY" in part:
            modality = part.split("::")[-1]
            phrases.append(f"is {modality}")
        elif "HAS_DURATION" in part:
            duration = part.split("::")[-1]
            phrases.append(f"takes {duration}")
        elif "REQUIRES" in part:
            env = part.split("::")[-1]
            phrases.append(f"can be done in {env}")
        elif "CONTRAINDICATED_FOR" in part and "NaN" not in part:
            contraindication = part.split("::")[-1]
            phrases.append(f"not recommended for {contraindication}")
    return "This activity " + ", ".join(phrases) + "." if phrases else "No rationale available."

def build_rationale(title, kg):
    attrs = kg.get(title, {})
    rationale_parts = []
    for rel, targets in attrs.items():
        unique_targets = list(set(targets))
        for target in unique_targets:
            rationale_parts.append(f"{rel}={target}")
    return format_rationale("; ".join(rationale_parts))

def filter_recent(history, candidates):
    recent_titles = {
        rec["activity"]
        for entry in history
        for rec in entry.get("recommendations", [])
    }
    return [c for c in candidates if c["activity"] not in recent_titles]

def recommend_activities(top_k, preferred_modality, username):
    activities = load_activities()
    kg = load_kg_edges()
    feedback: Dict[str, bool] = get_user_feedback(username)  # {title: liked_bool}
    history = get_recommendation_history(username)

    # Load pretrained DCL embeddings
    title_to_emb = load_activity_embeddings()  # {title: np.ndarray}
    # Build user embedding from liked activities; fallback to average
    liked_titles = [t for t, liked in feedback.items() if liked]
    if liked_titles:
        user_emb = np.mean([title_to_emb[t] for t in liked_titles if t in title_to_emb], axis=0)
    else:
        user_emb = np.mean([emb for emb in title_to_emb.values()], axis=0)

    # Rank candidates
    results: List[Dict] = []
    for activity in activities:
        if preferred_modality and activity["modality"] != preferred_modality:
            continue

        title = activity["title"]
        if title not in title_to_emb:
            # skip if embedding missing
            continue

        sim = cosine_similarity(user_emb, title_to_emb[title])

        # Optional small boost for matching liked modality cluster
        boost = 0.05 if any(
            feedback.get(fb_title) and activity["modality"] == next(
                (a["modality"] for a in activities if a["title"] == fb_title), None
            )
            for fb_title in liked_titles
        ) else 0.0

        score = round(sim + boost, 4)
        rationale = build_rationale(title, kg)
        results.append({
            "activity": title,
            "score": score,
            "rationale": rationale
        })

    # Filter out recent recommendations
    results = filter_recent(history, results)
    # Introduce variety for close scores
    random.shuffle(results)

    return results[:top_k]