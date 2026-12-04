import re
import pandas as pd
from backend.llm import ask_llm,LLMError
from backend.embeddings import query_similar

SAFE_BUILTINS = {
    "len": len, "sum": sum, "min": min, "max": max,
    "round": round, "abs": abs, "sorted": sorted,
    "list": list, "dict": dict, "str": str, "int": int, "float": float,
    "bool": bool, "set": set, "tuple": tuple, "any": any, "all": all,
}
BLOCKED_WORDS = [
    "import", "open", "exec", "eval", "compile",
    "os", "sys", "subprocess", "shutil", "pathlib",
    "io", "urlopen", "getattr", "setattr", "globals", "locals",
]
BLOCKED_PATTERNS = ["__", "read_", "to_csv", "to_excel", "to_json", "to_pickle", "to_sql"]


def is_safe_code(code: str) -> bool:
    code = code.strip()
    # 1. Must not be empty, multi-line, or have ';' to chain extra statements
    if not code or "\n" in code or ";" in code:
        return False
    # 2. Must assign to 'result' (e.g. "result = ...")
    if not re.match(r"^result\s*=", code):
        return False

    lower_code = code.lower()
    # 3. Block partial patterns like "__" or "read_"
    if any(pattern in lower_code for pattern in BLOCKED_PATTERNS):
        return False

    # 4. Block dangerous whole words (\b means word boundary, so "os" won't block "dominos")
    for word in BLOCKED_WORDS:
        if re.search(rf"\b{word}\b", lower_code):
            return False

    return True

def generate_pandas_code(question: str, df_columns: list[str], df: pd.DataFrame) -> str:
    categories = df["category"].dropna().unique().tolist()
    prompt = f"""
        The dataframe 'df' has columns: {df_columns}.
        A dictionary named 'statement_info' is also available.
        It contains: opening_balance, closing_balance, statement_start,
        statement_end, total_debit, total_credit, transaction_count.
        For questions asking these values, use statement_info directly.
        The 'category' column only contains: {categories}.
        If the question is about a general spending type (food, shopping, transport,
        bills, etc.) and a matching category exists in the list above, filter using
        the category column instead of searching description text. Only search
        description text for specific merchant names not covered by a category.
        For merchant/keyword text search, use df['description'].str.contains(keyword,
        case=False, na=False) directly — do NOT use 'keyword in df[...].values' or any
        exact-match guard condition.
        Write ONE line of pandas code (no explanation, no imports, no markdown)
        that answers: '{question}'. Assign the result to a variable named result.
        If truly unanswerable, set result = None.
        If the question is a greeting or asks who you are / what you can do
        (not about transactions), reply with just: CHAT.
        """
    code = ask_llm(prompt, temperature=0.0,system_prompt=None)
    code = code.strip().removeprefix("```python").removeprefix("```").removesuffix("```").strip()
    return code


def run_pandas_query(df: pd.DataFrame, question: str):
    df = df.sort_values("date")

    statement_info = {
        "opening_balance": df.iloc[0]["balance"] - df.iloc[0]["credit"] + df.iloc[0]["debit"],
        "closing_balance": df.iloc[-1]["balance"],
        "statement_start": df.iloc[0]["date"],
        "statement_end": df.iloc[-1]["date"],
        "total_debit": df["debit"].sum(),
        "total_credit": df["credit"].sum(),
        "transaction_count": len(df),
    }
    try:
        code = generate_pandas_code(question, list(df.columns), df)
        if code.strip(".").upper() == "CHAT":
            return "CHAT"
    except LLMError as e:
        print("code generation failed:", e)
        return None
    
    print("generated code:", code)
    
    if not is_safe_code(code):
        print("blocked unsafe code:", code)
        return None
    
    local_vars = {"df": df, "pd": pd, "statement_info": statement_info}
    try:
        exec(code, {"__builtins__": SAFE_BUILTINS}, local_vars)
        return local_vars.get("result")
    except Exception as e:
        print("exec failed:", e)
        return None


def answer_question(df: pd.DataFrame, question: str) -> str:
    pandas_result = run_pandas_query(df, question)
    if isinstance(pandas_result, str) and pandas_result == "CHAT":
        try:
            return ask_llm(question)
        except LLMError as e:
            return f"I'm FINSIGHT, your bank statement assistant. (AI error: {e})"

    if pandas_result is not None:
        is_multi_row = isinstance(pandas_result, (pd.DataFrame, pd.Series)) and len(pandas_result) > 1

        if is_multi_row:
            result_text = pandas_result.to_string()
            context = (
                f"User question: {question}\n"
                f"Exact computed result:\n{result_text}\n"
                f"Report EVERY row shown above, in Indian Rupees (₹). "
                f"Format as a markdown bullet list, one transaction per line, "
                f"with a blank line between each bullet. Do not recalculate."
            )
        else:
            result_text = str(pandas_result)
            context = (
                f"User question: {question}\n"
                f"Exact computed result: {result_text}\n"
                f"Report this single value in one short plain-language sentence. "
                f"Use ₹ only if it represents money, not for counts. Do not recalculate."
            )
        try:
            return ask_llm(context)
        except LLMError as e:
            return f"Computed result (AI phrasing unavailable: {e}):\n\n{result_text}"

    semantic_result = query_similar(question)
    if not semantic_result:
        return "Sorry, I couldn't find a reliable answer or matching transactions for this in your statement."

    matches_text = "\n\n".join(
        f"- {m['date']}: {m['description']} — ₹{m.get('debit', 0)}"
        for m in semantic_result
    )
    return (
        f"I don't have a verified total for this, but here are the matching "
        f"transactions:\n\n{matches_text}"
    )