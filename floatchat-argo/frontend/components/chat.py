# # frontend/components/chat.py
# """
# Chat interface component for FloatChat ARGO application.
# Handles message display, input processing, and chat history management.
# """

# import streamlit as st
# import time
# from typing import List, Dict, Any

# class ChatInterface:
#     """Handles chat UI components and message management"""
    
#     def __init__(self, session_key: str = "chat_messages"):
#         self.session_key = session_key
#         self.initialize_session()
    
#     def initialize_session(self):
#         """Initialize chat session state"""
#         if self.session_key not in st.session_state:
#             st.session_state[self.session_key] = []
    
#     def add_message(self, role: str, content: str, metadata: Dict = None):
#         """Add a message to chat history"""
#         message = {
#             "role": role,
#             "content": content,
#             "timestamp": time.time(),
#             "metadata": metadata or {}
#         }
#         st.session_state[self.session_key].append(message)
    
#     def render_message(self, message: Dict[str, Any]):
#         """Render a single chat message"""
#         role = message["role"]
#         content = message["content"]
        
#         if role == "user":
#             st.markdown(f"""
#             <div style="
#                 background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#                 color: white;
#                 padding: 1rem;
#                 border-radius: 15px;
#                 margin: 0.5rem 0;
#                 margin-left: 20%;
#                 box-shadow: 0 2px 10px rgba(102, 126, 234, 0.3);
#             ">
#                 <strong>You:</strong><br>
#                 {content}
#             </div>
#             """, unsafe_allow_html=True)
#         else:
#             st.markdown(f"""
#             <div style="
#                 background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
#                 color: white;
#                 padding: 1rem;
#                 border-radius: 15px;
#                 margin: 0.5rem 0;
#                 margin-right: 20%;
#                 box-shadow: 0 2px 10px rgba(240, 147, 251, 0.3);
#             ">
#                 <strong>FloatChat AI:</strong><br>
#                 {content}
#             </div>
#             """, unsafe_allow_html=True)
    
#     def render_chat_history(self):
#         """Render all chat messages"""
#         messages = st.session_state.get(self.session_key, [])
        
#         for message in messages:
#             self.render_message(message)
    
#     def get_chat_input(self, placeholder: str = "Ask about ARGO data..."):
#         """Get user input from chat interface"""
#         return st.chat_input(placeholder)
    
#     def clear_chat(self):
#         """Clear chat history"""
#         st.session_state[self.session_key] = []