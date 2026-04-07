"""Question parser for CSV and JSON formats."""

import pandas as pd
import json
from io import StringIO


def parse_csv(file_content):
    """
    Parse CSV file content into question objects.
    
    CSV format expected:
    - Multiple Choice: Question, Type(multiple_choice), Answer, Option_A, Option_B, Option_C, Option_D
    - Fill-in-blank: Question, Type(fill_blank), Answer
    
    Args:
        file_content (str or bytes): CSV file content
    
    Returns:
        list: List of question dictionaries
        str: Error message if parsing failed, None otherwise
    """
    try:
        if isinstance(file_content, bytes):
            file_content = file_content.decode('utf-8')
        
        df = pd.read_csv(StringIO(file_content))
        df.columns = df.columns.str.strip()  # Remove leading/trailing spaces
        
        questions = []
        
        for idx, row in df.iterrows():
            try:
                question_text = str(row.get('Question', '')).strip()
                question_type = str(row.get('Type', '')).strip().lower()
                correct_answer = str(row.get('Answer', '')).strip()
                
                if not question_text or not question_type or not correct_answer:
                    return None, f"Row {idx + 2}: Missing Question, Type, or Answer"
                
                if question_type == 'multiple_choice':
                    options = [
                        str(row.get('Option_A', '')).strip(),
                        str(row.get('Option_B', '')).strip(),
                        str(row.get('Option_C', '')).strip(),
                        str(row.get('Option_D', '')).strip(),
                    ]
                    
                    if not all(options):
                        return None, f"Row {idx + 2}: Multiple choice requires Option_A, Option_B, Option_C, Option_D"
                    
                    if correct_answer not in options:
                        return None, f"Row {idx + 2}: Answer must match one of the options"
                    
                    question = {
                        'id': idx,
                        'question': question_text,
                        'type': 'multiple_choice',
                        'correct_answer': correct_answer,
                        'options': options,
                        'attempts': 0,
                        'correct_count': 0
                    }
                
                elif question_type == 'fill_blank':
                    question = {
                        'id': idx,
                        'question': question_text,
                        'type': 'fill_blank',
                        'correct_answer': correct_answer,
                        'attempts': 0,
                        'correct_count': 0
                    }
                
                else:
                    return None, f"Row {idx + 2}: Type must be 'multiple_choice' or 'fill_blank'"
                
                questions.append(question)
            
            except Exception as e:
                return None, f"Row {idx + 2}: {str(e)}"
        
        if not questions:
            return None, "No valid questions found in CSV"
        
        return questions, None
    
    except Exception as e:
        return None, f"CSV parsing error: {str(e)}"


def parse_json(file_content):
    """
    Parse JSON file content into question objects.
    
    JSON format expected:
    [
        {
            "question": "...",
            "type": "multiple_choice" or "fill_blank",
            "correct_answer": "...",
            "options": [...] (only for multiple_choice)
        }
    ]
    
    Args:
        file_content (str or bytes): JSON file content
    
    Returns:
        list: List of question dictionaries
        str: Error message if parsing failed, None otherwise
    """
    try:
        if isinstance(file_content, bytes):
            file_content = file_content.decode('utf-8')
        
        data = json.loads(file_content)
        
        if not isinstance(data, list):
            return None, "JSON must be an array of questions"
        
        questions = []
        
        for idx, item in enumerate(data):
            try:
                question_text = str(item.get('question', '')).strip()
                question_type = str(item.get('type', '')).strip().lower()
                correct_answer = str(item.get('correct_answer', '')).strip()
                
                if not question_text or not question_type or not correct_answer:
                    return None, f"Question {idx + 1}: Missing 'question', 'type', or 'correct_answer'"
                
                if question_type == 'multiple_choice':
                    options = item.get('options', [])
                    if not isinstance(options, list) or len(options) < 2:
                        return None, f"Question {idx + 1}: Multiple choice requires 'options' array with at least 2 items"
                    
                    if correct_answer not in options:
                        return None, f"Question {idx + 1}: 'correct_answer' must be in 'options'"
                    
                    question = {
                        'id': idx,
                        'question': question_text,
                        'type': 'multiple_choice',
                        'correct_answer': correct_answer,
                        'options': options,
                        'attempts': 0,
                        'correct_count': 0
                    }
                
                elif question_type == 'fill_blank':
                    question = {
                        'id': idx,
                        'question': question_text,
                        'type': 'fill_blank',
                        'correct_answer': correct_answer,
                        'attempts': 0,
                        'correct_count': 0
                    }
                
                else:
                    return None, f"Question {idx + 1}: 'type' must be 'multiple_choice' or 'fill_blank'"
                
                questions.append(question)
            
            except Exception as e:
                return None, f"Question {idx + 1}: {str(e)}"
        
        if not questions:
            return None, "No questions found in JSON"
        
        return questions, None
    
    except json.JSONDecodeError as e:
        return None, f"JSON parsing error: {str(e)}"
    except Exception as e:
        return None, f"Error: {str(e)}"
