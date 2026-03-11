import streamlit as st
import json
import os
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Config & Setup ---
st.set_page_config(
    page_title="9701 Chemistry Agent",
    page_icon="🧪",
    layout="wide"
)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your CIE 9701 Chemistry Assistant. I answer questions based strictly on Past Paper Mark Schemes. Ask me anything!"}
    ]

# --- Helper Classes ---
class ChemistryAgent:
    def __init__(self, kb_path="chemistry_kb.json"):
        self.kb_path = kb_path
        self.kb = self.load_kb()
        
    def load_kb(self):
        if not os.path.exists(self.kb_path):
            st.error(f"Knowledge Base file not found: {self.kb_path}")
            return []
        with open(self.kb_path, 'r') as f:
            return json.load(f)

    def search_kb(self, query, top_k=3):
        """
        Simple keyword search.
        """
        if not self.kb:
            return []
            
        query_terms = set(re.findall(r'\w+', query.lower()))
        scores = []
        
        for entry in self.kb:
            # Search in both question and answer
            text = (entry['question'] + " " + entry['answer']).lower()
            score = 0
            for term in query_terms:
                if term in text:
                    score += 1
            
            if score > 0:
                scores.append((score, entry))
        
        # Sort by score desc
        scores.sort(key=lambda x: x[0], reverse=True)
        return [x[1] for x in scores[:top_k]]

# --- UI Layout ---

# Sidebar for Settings
with st.sidebar:
    st.header("Settings")
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or "sk-proj-xxx" in api_key:
        st.warning("⚠️ OpenAI API Key missing!")
        st.markdown("""
        1. Get a key from [OpenAI Platform](https://platform.openai.com/).
        2. Open `.env` file in this folder.
        3. Paste your key there.
        4. Restart this app.
        """)
        user_key = st.text_input("Or paste temporary key here:", type="password")
        if user_key:
            os.environ["OPENAI_API_KEY"] = user_key
            api_key = user_key
    else:
        st.success("✅ API Key loaded")

    st.divider()
    st.info("Current Knowledge Base: 2017 Summer (Sample)")

# Main Chat Interface
st.title("🧪 9701 Chemistry Examiner Agent")

# Load Agent
@st.cache_resource
def get_agent():
    return ChemistryAgent()

agent = get_agent()

# Display Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User Input
if prompt := st.chat_input("Ask a chemistry question (e.g. 'Define structural isomers')"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    # Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        # 1. Search KB
        relevant_entries = agent.search_kb(prompt)
        
        if not relevant_entries:
            response = "I couldn't find any specific past paper questions matching your query in my current database (2017 sample only)."
            message_placeholder.write(response)
        else:
            # Show sources in an expander
            with st.expander("📚 Found Reference Questions (Click to view)"):
                context_str = ""
                for i, entry in enumerate(relevant_entries):
                    st.markdown(f"**{entry['paper']} Q{entry['number']}**")
                    st.caption(f"Question: {entry['question'][:200]}...")
                    st.code(f"Mark Scheme: {entry['answer']}")
                    st.divider()
                    
                    context_str += f"--- EXAMPLE {i+1} ---\n"
                    context_str += f"SOURCE: {entry['paper']} Question {entry['number']}\n"
                    context_str += f"QUESTION:\n{entry['question']}\n"
                    context_str += f"MARK SCHEME / ANSWER:\n{entry['answer']}\n\n"

            # 2. Call LLM
            if not api_key or "sk-" not in api_key:
                st.warning("⚠️ **OpenAI API Key 未配置**")
                st.info("虽然没有 AI 生成最终回答，但我已经成功从知识库中找到了相关的真题和评分标准（见上方）。")
                st.markdown("### 🔍 检索结果分析")
                st.markdown("根据您的提问，我找到了以下相关考点：")
                for entry in relevant_entries:
                     st.markdown(f"- **{entry['paper']} Q{entry['number']}**: 涉及关键词 `{prompt}`")
                     st.markdown(f"> **标准答案核心点**: {entry['answer'][:100]}...")
                
                st.success("💡 **技术验证成功**：系统已具备“听懂问题 -> 找到真题 -> 提取标准答案”的核心能力。接上 OpenAI API 后，它就能像真人老师一样，把这些标准答案通过自然语言解释给学生听。")
            else:
                try:
                    import openai
                    client = openai.OpenAI(api_key=api_key)
                    
                    system_prompt = """You are a highly professional Cambridge International AS & A Level Chemistry (9701) Examiner and Teacher.
                    Your goal is to help students answer chemistry questions EXACTLY as required by the Mark Scheme.
                    
                    Rules:
                    1. ONLY use the provided "Relevant Past Questions & Mark Schemes" to guide your answer.
                    2. If the user asks a question that is similar to a past paper question, quote the specific marking points.
                    3. Use the exact terminology found in the Mark Schemes.
                    4. Explain WHY the answer is correct, referencing the specific chemical principles.
                    """
                    
                    full_prompt = f"USER QUESTION: {prompt}\n\nRELEVANT PAST QUESTIONS & MARK SCHEMES:\n{context_str}\n\nPlease answer the user's question using the style and precision of the Mark Schemes above."
                    
                    stream = client.chat.completions.create(
                        model="gpt-4o", # Or gpt-3.5-turbo
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": full_prompt}
                        ],
                        stream=True
                    )
                    
                    full_response = ""
                    for chunk in stream:
                        if chunk.choices[0].delta.content is not None:
                            full_response += chunk.choices[0].delta.content
                            message_placeholder.markdown(full_response + "▌")
                    
                    message_placeholder.markdown(full_response)
                    response = full_response
                    
                except Exception as e:
                    response = f"Error calling OpenAI: {str(e)}"
                    message_placeholder.error(response)

    # Save assistant message
    st.session_state.messages.append({"role": "assistant", "content": response})
