"""Utility functions for the quiz app."""

def check_answer(user_answer, correct_answer, question_type):
    """
    Check if user's answer matches the correct answer.
    
    Args:
        user_answer (str): User's provided answer
        correct_answer (str): The correct answer
        question_type (str): Type of question ('multiple_choice' or 'fill_blank')
    
    Returns:
        bool: True if correct, False otherwise
    """
    if question_type == 'multiple_choice':
        return user_answer == correct_answer
    elif question_type == 'fill_blank':
        # Case-insensitive matching for fill-in-the-blank
        return user_answer.strip().lower() == correct_answer.strip().lower()
    return False


def format_accuracy(correct, total):
    """
    Format accuracy as a percentage string.
    
    Args:
        correct (int): Number of correct answers
        total (int): Total number of questions
    
    Returns:
        str: Formatted accuracy percentage
    """
    if total == 0:
        return "0%"
    percentage = (correct / total) * 100
    return f"{percentage:.1f}%"


def calculate_stats(answers_history):
    """
    Calculate quiz statistics from answers history.
    
    Args:
        answers_history (list): List of dicts with 'correct' (bool) keys
    
    Returns:
        dict: Statistics including total, correct, accuracy
    """
    if not answers_history:
        return {"total": 0, "correct": 0, "accuracy": "0%"}
    
    total = len(answers_history)
    correct = sum(1 for answer in answers_history if answer.get("correct", False))
    accuracy = format_accuracy(correct, total)
    
    return {
        "total": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": accuracy
    }
