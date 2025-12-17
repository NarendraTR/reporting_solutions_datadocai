# """  
# Combined Streamlit entry point that lets users choose between the Azure GPT  
# (`app.py`) and Claude (`Claude_app.py`) experiences without modifying their  
# existing structures.  
# """
  
# from __future__ import annotations
  
# import streamlit as st
  
# import app as gpt_app  
# import Claude_app as claude_app

  
# def _disable_claude_context_snapshot():  
#     if hasattr(claude_app, "SHOW_CONTEXT_SNAPSHOT"):  
#         claude_app.SHOW_CONTEXT_SNAPSHOT = False

  
# APP_CHOICES = {  
#     "Azure GPT (OpenAI)": {  
#         "description": "Chat with the RS workbook using the Azure OpenAI GPT-4o deployment.",  
#         "runner": gpt_app.main,  
#         "page_config": {"page_title": "RS Chatbot", "layout": "wide"},  
#         "pre_run": None,  
#     },  
#     "Claude 3.5 Haiku": {  
#         "description": "Chat with the RS workbook using the Anthropic Claude experience.",  
#         "runner": claude_app.main,  
#         "page_config": {"page_title": "RS Chatbot - Claude", "layout": "wide"},  
#         "pre_run": _disable_claude_context_snapshot,  
#     },  
# }

  
# def _patch_page_config_guard():  
#     """  
#     Ensure that st.set_page_config is only honored once so downstream modules  
#     can still call their own main() functions without raising duplicate-config  
#     errors.  
#     """
  
#     original_set_page_config = getattr(  
#         st,  
#         "_gtp_claude_original_page_config",  
#         st.set_page_config,  
#     )  
#     setattr(st, "_gtp_claude_original_page_config", original_set_page_config)  
#     called = {"value": False}
  
#     def guarded_set_page_config(*args, **kwargs):  
#         if called["value"]:  
#             return  
#         called["value"] = True  
#         return original_set_page_config(*args, **kwargs)
  
#     st.set_page_config = guarded_set_page_config  
#     if hasattr(gpt_app, "st"):  
#         gpt_app.st.set_page_config = guarded_set_page_config  
#     if hasattr(claude_app, "st"):  
#         claude_app.st.set_page_config = guarded_set_page_config
  
#     return guarded_set_page_config

  
# def _clear_app_specific_state(new_choice: str):  
#     """  
#     Clear session state variables that might conflict when switching between apps.  
#     """  
#     # Store the selection before clearing  
#     selection = st.session_state.get("_gtp_claude_selection")
      
#     # List of keys to preserve  
#     preserve_keys = {"_gtp_claude_selection", "_gtp_claude_original_page_config"}
      
#     # Get all keys to remove  
#     keys_to_remove = [key for key in st.session_state.keys() if key not in preserve_keys]
      
#     # Remove the keys  
#     for key in keys_to_remove:  
#         del st.session_state[key]
      
#     # Restore the selection  
#     if selection:  
#         st.session_state["_gtp_claude_selection"] = selection

  
# def _model_selector(options: list[str], default_choice: str) -> str:  
#     stored = st.session_state.get("_gtp_claude_selection", default_choice)  
#     if stored not in options:  
#         stored = options[0]
      
#     selection = st.sidebar.radio(  
#         "Select which chatbot to run",  
#         options,  
#         index=options.index(stored),  
#         help="Switch between the Azure GPT and Claude RS chatbot experiences.",  
#     )
      
#     # If selection changed, clear app-specific state  
#     if stored != selection:  
#         st.session_state["_gtp_claude_selection"] = selection  
#         _clear_app_specific_state(selection)  
#         st.rerun()
      
#     st.sidebar.caption(APP_CHOICES[selection]["description"])  
#     return selection

  
# def main():  
#     safe_set_page_config = _patch_page_config_guard()  
#     option_list = list(APP_CHOICES.keys())  
#     default_choice = st.session_state.get("_gtp_claude_selection", option_list[0])  
#     if default_choice not in option_list:  
#         default_choice = option_list[0]  
#     safe_set_page_config(**APP_CHOICES[default_choice]["page_config"])
  
#     st.sidebar.title("Chatbot Selector")  
#     choice = _model_selector(option_list, default_choice)
  
#     runner = APP_CHOICES[choice]["runner"]  
#     pre_run = APP_CHOICES[choice].get("pre_run")  
#     try:  
#         if callable(pre_run):  
#             pre_run()  
#         runner()  
#     except Exception as exc:  
#         st.error(f"Unable to launch the selected chatbot: {exc}")  
#         st.exception(exc)  # This will show the full traceback for debugging

  
# if __name__ == "__main__":  
#     main()  

"""    
Combined Streamlit entry point that lets users choose between the Azure GPT    
(`app.py`) and Claude (`Claude_app.py`) experiences without modifying their    
existing structures.    
"""

from __future__ import annotations
    
import streamlit as st
    
import app as gpt_app    
import Claude_app as claude_app

def _disable_gpt_workbook():
    if hasattr(gpt_app, "SHOW_WORKBOOK_UI"):
        gpt_app.SHOW_WORKBOOK_UI = False

def _disable_claude_stuff():
    if hasattr(claude_app, "SHOW_CONTEXT_SNAPSHOT"):
        claude_app.SHOW_CONTEXT_SNAPSHOT = False
    if hasattr(claude_app, "SHOW_WORKBOOK_UI"):
        claude_app.SHOW_WORKBOOK_UI = False

    
APP_CHOICES = {    
    "GPT (OpenAI)": {    
        "description": "Chat with the RS workbook using Azure OpenAI GPT-4o. Auto-switches to New Template sheet for Very Critical reports.",    
        "runner": gpt_app.main,    
        "page_config": {"page_title": "RS Chatbot - Azure GPT", "layout": "wide"},    
        "pre_run": _disable_gpt_workbook,    
    },    
    "Claude 3.5 Haiku": {    
        "description": "Chat with the RS workbook using Anthropic Claude 3.5 Haiku. Auto-switches to New Template sheet for Very Critical reports.",    
        "runner": claude_app.main,    
        "page_config": {"page_title": "RS Chatbot - Claude", "layout": "wide"},    
        "pre_run": _disable_claude_stuff,    
    },    
}

    
def _patch_page_config_guard():    
    """    
    Ensure that st.set_page_config is only honored once so downstream modules    
    can still call their own main() functions without raising duplicate-config    
    errors.    
    """
    
    original_set_page_config = getattr(    
        st,    
        "_gtp_claude_original_page_config",    
        st.set_page_config,    
    )    
    setattr(st, "_gtp_claude_original_page_config", original_set_page_config)    
    called = {"value": False}
    
    def guarded_set_page_config(*args, **kwargs):    
        if called["value"]:    
            return    
        called["value"] = True    
        return original_set_page_config(*args, **kwargs)
    
    st.set_page_config = guarded_set_page_config    
    if hasattr(gpt_app, "st"):    
        gpt_app.st.set_page_config = guarded_set_page_config    
    if hasattr(claude_app, "st"):    
        claude_app.st.set_page_config = guarded_set_page_config
    
    return guarded_set_page_config

    
def _clear_app_specific_state(new_choice: str):    
    """    
    Clear session state variables that might conflict when switching between apps.    
    Preserves only the app selector state.  
    """    
    # Store the selection before clearing    
    selection = st.session_state.get("_gtp_claude_selection")
        
    # List of keys to preserve across app switches  
    preserve_keys = {  
        "_gtp_claude_selection",   
        "_gtp_claude_original_page_config",  
        # Add any other keys you want to preserve when switching apps  
    }
        
    # Get all keys to remove    
    keys_to_remove = [key for key in list(st.session_state.keys()) if key not in preserve_keys]
        
    # Remove the keys    
    for key in keys_to_remove:    
        del st.session_state[key]
        
    # Restore the selection    
    if selection:    
        st.session_state["_gtp_claude_selection"] = selection

    
def _model_selector(options: list[str], default_choice: str) -> str:  
    """  
    Renders a radio button selector for choosing between chatbot models.  
    """  
    stored = st.session_state.get("_gtp_claude_selection", default_choice)    
    if stored not in options:    
        stored = options[0]
        
    selection = st.sidebar.radio(    
        "🤖 Select LLM",    
        options,    
        index=options.index(stored),    
    )
        
    # If selection changed, clear app-specific state and rerun  
    if stored != selection:    
        st.session_state["_gtp_claude_selection"] = selection    
        _clear_app_specific_state(selection)    
        st.rerun()
        
    return selection

    
def main():    
    # Patch page config to prevent duplicate calls  
    safe_set_page_config = _patch_page_config_guard()  
      
    # Get option list and default choice  
    option_list = list(APP_CHOICES.keys())    
    default_choice = st.session_state.get("_gtp_claude_selection", option_list[0])    
    if default_choice not in option_list:    
        default_choice = option_list[0]  
      
    # Set page config once  
    safe_set_page_config(**APP_CHOICES[default_choice]["page_config"])
    
    # Render logo and model selector in sidebar  
    # st.sidebar.image("thomson_reuters_logo.png", use_container_width=True)  # Uncomment and update path/URL once logo is available
    choice = _model_selector(option_list, default_choice)
    
    # Get runner and pre-run function  
    runner = APP_CHOICES[choice]["runner"]    
    pre_run = APP_CHOICES[choice].get("pre_run")  
      
    try:    
        # Run pre-run hook if exists  
        if callable(pre_run):    
            pre_run()  
          
        # Run the selected app  
        runner()  
          
    except Exception as exc:    
        st.error(f"❌ Unable to launch the selected chatbot: {exc}")  
          
        # Show detailed error in expander  
        with st.expander("🔍 View Error Details"):  
            st.exception(exc)
          
        # Provide troubleshooting tips  
        st.info("""  
        **Troubleshooting Tips:**  
        1. Ensure you're connected to Thomson Reuters internal network or VPN  
        2. Check that both workbook files exist at the specified paths  
        3. Verify the 'New Template' sheet exists in the documentation workbook  
        4. Try refreshing the page or switching to the other chatbot model  
        """)

    
if __name__ == "__main__":    
    main()  