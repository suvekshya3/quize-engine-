"""Spaced repetition algorithm and quiz management logic."""

import random


class SpacedRepetitionEngine:
    """
    Manages spaced repetition algorithm for quiz questions.
    
    Algorithm:
    - Tracks correct/incorrect answers per question
    - Questions answered incorrectly are weighted 2.5x more likely to appear
    - Correct answers are shuffled to end of queue
    """
    
    def __init__(self, questions):
        """
        Initialize the engine with a list of questions.
        
        Args:
            questions (list): List of question dictionaries
        """
        self.all_questions = questions
        self.question_queue = list(range(len(questions)))  # Queue of question IDs
        self.current_index = 0
        random.shuffle(self.question_queue)
    
    def get_next_question(self):
        """
        Get the next question to display.
        
        Returns:
            dict or None: Next question object, or None if quiz is complete
        """
        if self.current_index >= len(self.question_queue):
            return None
        
        question_id = self.question_queue[self.current_index]
        return self.all_questions[question_id]
    
    def submit_answer(self, is_correct):
        """
        Process answer submission and update question ordering.
        
        Args:
            is_correct (bool): Whether the answer was correct
        """
        if self.current_index >= len(self.question_queue):
            return
        
        question_id = self.question_queue[self.current_index]
        question = self.all_questions[question_id]
        
        # Update attempt and correct count
        question['attempts'] += 1
        if is_correct:
            question['correct_count'] += 1
        
        # Remove current question from queue
        self.question_queue.pop(self.current_index)
        
        # Apply spaced repetition logic
        if not is_correct:
            # Wrong answer: add back to queue with higher priority
            # Calculate weight: 2.5x frequency for wrong answers
            num_wrong = question['attempts'] - question['correct_count']
            weight = int(2.5 * num_wrong)
            
            # Add multiple copies to increase frequency
            for _ in range(weight):
                self.question_queue.append(question_id)
        else:
            # Correct answer: shuffle to end of queue (lower priority)
            self.question_queue.append(question_id)
        
        # Shuffle the queue to randomize order (except for weighting)
        random.shuffle(self.question_queue)
        
        # Keep current_index if there are more questions
        if self.current_index >= len(self.question_queue):
            self.current_index = len(self.question_queue) - 1 if self.question_queue else 0
    
    def is_complete(self):
        """
        Check if the quiz is complete.
        
        Returns:
            bool: True if all questions have been answered at least once
        """
        return self.current_index >= len(self.question_queue) or len(self.question_queue) == 0
    
    def get_progress(self):
        """
        Get current quiz progress.
        
        Returns:
            dict: Progress statistics
        """
        total_unique = len(self.all_questions)
        answered_count = sum(1 for q in self.all_questions if q['attempts'] > 0)
        correct_total = sum(q['correct_count'] for q in self.all_questions)
        attempts_total = sum(q['attempts'] for q in self.all_questions)
        
        return {
            'total_unique_questions': total_unique,
            'answered_unique': answered_count,
            'total_attempts': attempts_total,
            'total_correct': correct_total,
            'remaining_in_queue': len(self.question_queue)
        }
    
    def reset(self):
        """Reset all question tracking and restart the quiz."""
        for question in self.all_questions:
            question['attempts'] = 0
            question['correct_count'] = 0
        
        self.question_queue = list(range(len(self.all_questions)))
        self.current_index = 0
        random.shuffle(self.question_queue)
