from openai import OpenAI, skills
import streamlit as st
from streamlit_js_eval import streamlit_js_eval

st.set_page_config(page_title="OpenAI Streamlit Chat", page_icon="🤖", layout="wide")
st.title("OpenAI Streamlit Chat")

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False

def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True

if not st.session_state.setup_complete:
    st.subheader("Personal information", divider="orange")

    if "name" not in st.session_state:
        st.session_state.name = ""
    if "experience" not in st.session_state:
        st.session_state.experience = ""
    if "skills" not in st.session_state:
        st.session_state.skills = ""

    st.session_state.name = st.text_input(label="Name", max_chars=40, value=st.session_state.name, placeholder="Enter your name")

    st.session_state.experience = st.text_area(label="Experience", value=st.session_state.experience, height=None, max_chars=200, placeholder="Describe your experience")

    st.session_state.skills = st.text_area(label="Skills", value=st.session_state.skills, height=None, max_chars=200, placeholder="List your skills")

    st.write(f"**Name**: {st.session_state.name}")
    st.write(f"**Experience**: {st.session_state.experience}")
    st.write(f"**Skills**: {st.session_state.skills}")

    st.subheader("Company and Position", divider="orange")

    if "level" not in st.session_state:
        st.session_state.level = "Junior"
    if "position" not in st.session_state:
        st.session_state.position = "Data Scientist"
    if "company" not in st.session_state:
        st.session_state.company = "Company A"

    col1, col2 = st.columns(2)

    with col1:
        st.session_state.level = st.radio("Choose your level", key="visibility", options=["Junior", "Mid-level", "Senior"], index=0, horizontal=True)

    with col2:
        st.session_state.position = st.selectbox("Select your position", options=["Software Engineer", "Data Scientist", "Product Manager"], index=0)

    st.session_state.company = st.selectbox("Select your company", options=["Company A", "Company B", "Company C"], index=0)

    st.write(f"**Level**: {st.session_state.level} | Position: {st.session_state.position} | Company: {st.session_state.company}")

    if st.button("Start Interview", on_click=complete_setup):
        st.write("Setup complete! You can now start the interview.")

if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:
    st.info("""
        Start by introducing yourself and your background. Then, ask any questions you have about the company, position, or interview process. The assistant will respond based on the information you provided during setup.
        """,
        # icon=":information_source:"
    )
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    if "openai_model" not in st.session_state:
        st.session_state.openai_model = "gpt-4o"

    if not st.session_state.messages:
        st.session_state.messages = [{"role": "system", "content": f"You are a helpful assistant. The user is a {st.session_state.level} {st.session_state.position} at {st.session_state.company}. Their name is {st.session_state.name}. They have the following experience: {st.session_state.experience}. They have the following skills: {st.session_state.skills}."}]

    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    if st.session_state.user_message_count < 5: 
        if prompt := st.chat_input("Ask me anything!", max_chars=1000):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            if st.session_state.user_message_count < 4:
                with st.chat_message("assistant"):
                    stream = client.chat.completions.create(
                        model=st.session_state.openai_model,
                        messages=[{"role": m["role"], "content": m["content"]}
                                for m in st.session_state.messages if m["role"] != "user"],
                        stream=True,
                    )
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": response})

            st.session_state.user_message_count += 1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.write("Fetching feedback!")

if st.session_state.feedback_shown:
    st.subheader("Feedback", divider="orange")

    conversation_history = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in st.session_state.messages if msg["role"] != "system"])

    feedback_client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    feedback_completion = feedback_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that provides feedback on a user's interview performance. Before the feedback give a score of 1 to 10. Follow the format: Overall Score: //Your score//. Feedback: //Your feedback//. Give only feedback on the user's performance and do not provide any additional information."},
            {"role": "user", "content": f"This is the interview you need to evaluate. Keep in mind that you are only a tool. And you should not provide any additional information."}
        ]
    )

    st.write(f"**Feedback:** {feedback_completion.choices[0].message['content']}")

    if st.button("Restart Interview", type="primary"):
        streamlit_js_eval(js_expression="parent.window.location.reload();", key="reload")

