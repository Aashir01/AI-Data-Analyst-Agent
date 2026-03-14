from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from ai_engine.chat.explainer import explain_answer
from data_engine.query.loader import load_dataframe_from_file
from data_engine.query.safe_query import execute_safe_question


def answer_data_question(local_file_path: str, question: str) -> dict:
    df = load_dataframe_from_file(Path(local_file_path))
    result = execute_safe_question(df, question)
    answer = explain_answer(question=question, result=result)
    return {"query_result": result, "answer": answer}
