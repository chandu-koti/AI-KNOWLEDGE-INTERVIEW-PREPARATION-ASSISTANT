import pytest
from src.interview.evaluator import evaluate_candidate_answer

def test_evaluate_empty_answer():
    res = evaluate_candidate_answer("What is a decorator?", "")
    assert res["score"] == 0.0
    assert len(res["improvements"]) > 0

def test_evaluate_strong_answer():
    question = "What is a decorator in Python?"
    # Answer contains key matching terms: "decorator", "wrap", "function", "inner", "syntax"
    answer = "A decorator in Python is a function that takes another function as an argument, wraps its behavior in an inner nested function, and returns the nested function. We write decorators using the @ symbol syntax."
    
    res = evaluate_candidate_answer(question, answer)
    assert res["score"] >= 75.0
    assert "Demonstrated solid domain terminology and technical keyword density." in res["strengths"]

def test_evaluate_weak_answer():
    question = "Explain state management in LangGraph."
    answer = "It is nice and easy."
    
    res = evaluate_candidate_answer(question, answer)
    assert res["score"] < 50.0
    assert len(res["improvements"]) > 0
