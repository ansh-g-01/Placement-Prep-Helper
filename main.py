import streamlit as st
import json
import os

# Folder where your JSON files are stored
DATA_FOLDER = "."

# List your available sections (json files without .json)
sections = [f[:-5] for f in os.listdir(DATA_FOLDER) if f.endswith(".json")]

# Sidebar: Select section (no "All")
selected_section = st.sidebar.selectbox("Select Section", sections)

@st.cache_data
def load_questions_for_section(section_name):
    path = os.path.join(DATA_FOLDER, f"{section_name}.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

questions = load_questions_for_section(selected_section)

# Extract unique topics/tags for filter inside section
all_topics = sorted(set(t.strip() for q in questions for t in q.get('topic_tags', '').split(',') if t.strip()))

if "index" not in st.session_state or st.session_state.get("current_section") != selected_section:
    st.session_state.index = 0
    st.session_state.current_section = selected_section

# Sidebar: Filter by topic/tag (multi-select)
selected_topics = st.sidebar.multiselect("Filter by Topics/Tags", options=all_topics)

# Sidebar: Jump to question by exact ID
jump_id = st.sidebar.text_input("Jump to Question ID (exact)")

# Filter questions by selected topics/tags
filtered_questions = questions
if selected_topics:
    filtered_questions = [
        q for q in questions
        if any(topic.strip() in selected_topics for topic in q.get('topic_tags', '').split(','))
    ]

# Jump to question by ID if provided
if jump_id:
    matching = [i for i, q in enumerate(filtered_questions) if str(q['id']) == jump_id.strip()]
    if matching:
        st.session_state.index = matching[0]
    else:
        st.sidebar.warning(f"Question ID {jump_id} not found in filtered questions.")

# Keep index in bounds
if st.session_state.index >= len(filtered_questions):
    st.session_state.index = 0
if st.session_state.index < 0:
    st.session_state.index = 0

# Navigation functions
def next_q():
    if st.session_state.index < len(filtered_questions) - 1:
        st.session_state.index += 1

def prev_q():
    if st.session_state.index > 0:
        st.session_state.index -= 1

# Navigation buttons
col1, col2, col3 = st.columns([1, 4, 1])
with col1:
    st.button("⬅ Previous", on_click=prev_q)
with col3:
    st.button("Next ➡", on_click=next_q)

# Show question or info if none match filters
if filtered_questions:
    q = filtered_questions[st.session_state.index]

    st.markdown(f"""
    <div style='font-family:Arial; line-height:1.6; max-width:900px;'>
        <h3>Q{q['id']}: {q['question_text']}</h3>
        <ul>
            <li><b>A)</b> {q['option_A']}</li>
            <li><b>B)</b> {q['option_B']}</li>
            <li><b>C)</b> {q['option_C']}</li>
            <li><b>D)</b> {q['option_D']}</li>
        </ul>
        <p><b style='color:green;'>✅ Correct Answer:</b> {q['correct_option']}</p>
        <p><b>📌 Short Explanation:</b> {q['short_explanation']}</p>
        <p><b>📝 Detailed Explanation:</b> {q['detailed_explanation']}</p>
        <p><b>🏷️ Topic Tags:</b> {q['topic_tags']}</p>
        <p><b>🎯 Difficulty:</b> {q['difficulty']}</p>
        <p><b>🌐 Source:</b> <a href='{q['source_urls']}' target='_blank'>{q['source_urls']}</a> (Date: {q['source_dates']})</p>
        <p><b>🧪 Likely Online Assessment?:</b> {q['likely_online_assessment']}</p>
        <p><i>Question {st.session_state.index + 1} of {len(filtered_questions)}</i></p>
    </div>
    """, unsafe_allow_html=True)
else:
    st.info("No questions match the selected filters.")
