"""Main Streamlit app for Memory Retention Quiz."""

import streamlit as st # pyright: ignore[reportMissingImports]
import random
from question_parser import parse_csv, parse_json
from quiz_engine import SpacedRepetitionEngine
from utils import check_answer, calculate_stats


# Page config
st.set_page_config(
    page_title="Memory Retention Quiz",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Memory Retention Quiz")
st.markdown("""
Learn smarter with **spaced repetition**! Upload your questions, take quizzes, 
and the app intelligently repeats questions you struggle with to boost retention.
---
""")

# Initialize session state
if 'engine' not in st.session_state:
    st.session_state.engine = None
if 'answers_history' not in st.session_state:
    st.session_state.answers_history = []
if 'quiz_started' not in st.session_state:
    st.session_state.quiz_started = False
if 'current_answer' not in st.session_state:
    st.session_state.current_answer = None
if 'feedback' not in st.session_state:
    st.session_state.feedback = None

# Sidebar: File Upload
with st.sidebar:
    st.header("📚 Upload Questions")
    
    uploaded_file = st.file_uploader(
        "Upload CSV or JSON file",
        type=['csv', 'json'],
        help="CSV: Question, Type, Answer, Option_A, Option_B, Option_C, Option_D\nJSON: [{question, type, correct_answer, options}]"
    )
    
    if uploaded_file:
        try:
            file_content = uploaded_file.read()
            
            if uploaded_file.name.endswith('.csv'):
                questions, error = parse_csv(file_content)
            else:  # .json
                questions, error = parse_json(file_content)
            
            if error:
                st.error(f"❌ Parse Error: {error}")
            else:
                st.success(f"✅ Loaded {len(questions)} questions!")
                
                if st.button("🚀 Start Quiz"):
                    st.session_state.engine = SpacedRepetitionEngine(questions)
                    st.session_state.quiz_started = True
                    st.session_state.answers_history = []
                    st.session_state.current_answer = None
                    st.session_state.feedback = None
                    st.rerun()
        
        except Exception as e:
            st.error(f"❌ Upload Error: {str(e)}")
    
    st.divider()
    st.markdown("""
    ### 📖 How it works:
    1. **Upload** your questions (CSV or JSON)
    2. **Take the quiz** — answer questions honestly
    3. **Spaced Repetition** — wrong answers appear 2-3x more often
    4. Questions you keep getting right? They'll show up less frequently!
    """)


# Main Quiz Area
if st.session_state.quiz_started and st.session_state.engine:
    engine = st.session_state.engine
    progress = engine.get_progress()
    
    # Top Progress Bar
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Attempts", progress['total_attempts'])
    with col2:
        st.metric("Correct Answers", progress['total_correct'])
    with col3:
        if progress['total_attempts'] > 0:
            accuracy = (progress['total_correct'] / progress['total_attempts']) * 100
            st.metric("Accuracy", f"{accuracy:.1f}%")
        else:
            st.metric("Accuracy", "0%")
    
    st.divider()
    
    # Check if quiz is complete
    if engine.is_complete() and progress['total_attempts'] > 0:
        st.success("🎉 Quiz Complete!")
        st.markdown("### 📊 Final Results")
        
        stats = calculate_stats(st.session_state.answers_history)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Questions Answered", stats['total'])
        with col2:
            st.metric("Correct", stats['correct'])
        with col3:
            st.metric("Incorrect", stats['incorrect'])
        with col4:
            st.metric("Accuracy", stats['accuracy'])
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Restart Quiz"):
                engine.reset()
                st.session_state.answers_history = []
                st.session_state.current_answer = None
                st.session_state.feedback = None
                st.rerun()
        with col2:
            if st.button("📤 Back to Upload"):
                st.session_state.quiz_started = False
                st.session_state.engine = None
                st.rerun()
    
    else:
        # Display current question
        current_question = engine.get_next_question()
        
        if current_question:
            st.markdown(f"### Question {progress['total_attempts'] + 1}")
            st.markdown(f"**{current_question['question']}**")
            
            # Show previous feedback if exists
            if st.session_state.feedback:
                if st.session_state.feedback['is_correct']:
                    st.success(f"✅ Correct! Answer: {st.session_state.feedback['correct_answer']}")
                else:
                    st.error(f"❌ Incorrect. Your answer: {st.session_state.feedback['user_answer']}")
                    st.info(f"Correct answer: {st.session_state.feedback['correct_answer']}")
            
            st.divider()
            
            # Input based on question type
            if current_question['type'] == 'multiple_choice':
                st.session_state.current_answer = st.radio(
                    "Select your answer:",
                    options=current_question['options'],
                    key=f"radio_{current_question['id']}"
                )
            
            else:  # fill_blank
                st.session_state.current_answer = st.text_input(
                    "Type your answer:",
                    key=f"text_{current_question['id']}"
                )
            
            # Submit button
            if st.button("✓ Submit Answer"):
                if st.session_state.current_answer is None or st.session_state.current_answer.strip() == "":
                    st.warning("Please provide an answer before submitting.")
                else:
                    # Check answer
                    is_correct = check_answer(
                        st.session_state.current_answer,
                        current_question['correct_answer'],
                        current_question['type']
                    )
                    
                    # Record answer
                    st.session_state.answers_history.append({
                        'question_id': current_question['id'],
                        'question': current_question['question'],
                        'user_answer': st.session_state.current_answer,
                        'correct_answer': current_question['correct_answer'],
                        'correct': is_correct
                    })
                    
                    # Store feedback for display
                    st.session_state.feedback = {
                        'is_correct': is_correct,
                        'user_answer': st.session_state.current_answer,
                        'correct_answer': current_question['correct_answer']
                    }
                    
                    # Update engine
                    engine.submit_answer(is_correct)
                    st.session_state.current_answer = None
                    
                    st.rerun()


else:
    # Welcome screen
    st.markdown("""
    ## 🚀 Get Started
    
    **Steps:**
    1. Click the **Upload Questions** section in the left sidebar
    2. Select your CSV or JSON file with questions
    3. Click **Start Quiz**
    4. Answer each question — the app will intelligently repeat questions you struggle with!
    
    ---
    
    ### 📝 File Format Examples
    
    **CSV Format:**
    ```
    Question,Type,Answer,Option_A,Option_B,Option_C,Option_D
    What is 2+2?,multiple_choice,4,3,4,5,6
    The capital of France is ___,fill_blank,Paris
    ```
    
    **JSON Format:**
    ```json
    [
        {
            "question": "What is 2+2?",
            "type": "multiple_choice",
            "correct_answer": "4",
            "options": ["3", "4", "5", "6"]
        },
        {
            "question": "The capital of France is ___",
            "type": "fill_blank",
            "correct_answer": "Paris"
        }
    ]
    ```
    """)
