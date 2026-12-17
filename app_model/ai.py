
from openai import OpenAI, OpenAIError

from app_model.earthquake_summary import EarthquakeSummary

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "groq"            
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-20b"},
}

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."]

    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore")
    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string())

    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:                       # a short list of categories
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items()))

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    if "mag" in df.columns:
        top_10 = df.sort_values("mag", ascending=False).head(10)
        lines.append("Top 10 earthquakes by highest magnitude:")
        lines.append(top_10.to_string(index=False))

        strong = df[df["mag"] >= 5]
        lines.append(f"Earthquakes with magnitude 5 or higher: {len(strong)}")

    if "depth_km" in df.columns:
        deepest = df.sort_values("depth_km", ascending=False).head(10)
        lines.append("Top 10 deepest earthquakes:")
        lines.append(deepest.to_string(index=False))

        deep = df[df["depth_km"] >= 50]
        lines.append(f"Earthquakes at least 50 km deep: {len(deep)}")

    if "significance" in df.columns:
        significant = df.sort_values("significance", ascending=False).head(10)
        lines.append("Top 10 earthquakes by significance:")
        lines.append(significant.to_string(index=False))

    if "tsunami" in df.columns:
        flagged = df[df["tsunami"] == 1]
        lines.append(f"Earthquakes with a tsunami flag: {len(flagged)}")

    if "time" in df.columns:
        daily_counts = EarthquakeSummary(df).count_by_day()
        lines.append("Number of earthquakes per day:")
        lines.append(daily_counts.to_string())

    return "\n".join(lines)
    


def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content