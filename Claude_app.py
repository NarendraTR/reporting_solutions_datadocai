# import json
# import os

# import anthropic
# import pandas as pd
# import requests
# import streamlit as st

# # -------------------------------
# # USER CONFIG
# # -------------------------------

# EXCEL_PATH = r"RS Data for Report Bridge.xlsx"
# SHEET_NAME = "Sheet1"
# workspace_id = "NarendraTesto880"
# ANTHROPIC_TOKEN_URL = "https://aiplatform.gcs.int.thomsonreuters.com/v1/anthropic/token"
# MAX_ROWS = 1200
# LOGO_URL = r"C:\Users\6122153\Downloads\tr_hrz_logo_rgb_color.png"
# SHOW_CONTEXT_SNAPSHOT = False


# def fetch_anthropic_credentials(workspace_id: str) -> dict:
#     payload = {"workspace_id": workspace_id}
#     resp = requests.post(ANTHROPIC_TOKEN_URL, headers=None, json=payload)
#     resp.raise_for_status()
#     return json.loads(resp.content)


# def init_anthropic_client(credentials: dict) -> anthropic.Anthropic:
#     return anthropic.Anthropic(api_key=credentials["anthropic_api_key"])


# def load_rs_context_from_excel(
#     path: str,
#     sheet_name: str = "RS",
#     max_rows: int | None = 1200,
#     always_first: list[str] | None = None,
# ) -> str:
#     import numpy as np

#     def norm_val(v) -> str:
#         if pd.isna(v):
#             return ""
#         s = str(v)
#         if not s:
#             return ""
#         s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ").strip()
#         s = " ".join(s.split())
#         s = s.replace("\n", " ⏎ ")
#         return s

#     df = pd.read_excel(path, sheet_name=sheet_name, dtype=str)
#     df = df.replace({np.nan: ""})
#     df = df[~(df.apply(lambda r: all((str(x) == "" for x in r)), axis=1))]
#     cols = list(df.columns)

#     total_rows = len(df)
#     if max_rows is None or max_rows <= 0:
#         take = total_rows
#     else:
#         take = min(total_rows, max_rows)

#     always_first = always_first or [
#         "Team Member(s)",
#         "Team Members",
#         "Team Member",
#         "Name of Workflows/Processes/Dashboards/Reports",
#         "Active",
#         "EA Pillars",
#         "Segment L1",
#         "Criticality",
#         "Project, Recurring, Ad-hoc",
#         "Manual/Automated",
#         "Automation Status",
#     ]
#     canon_first = {c.lower() for c in always_first}

#     def row_print_order():
#         first = [c for c in cols if c.lower() in canon_first]
#         rest = [c for c in cols if c.lower() not in canon_first]
#         return first + rest

#     ordered_cols = row_print_order()

#     lines = []
#     lines.append(
#         f"Reporting Solutions Context — workbook: {os.path.basename(path)} — sheet: {sheet_name}"
#     )
#     lines.append("### SCHEMA")
#     for c in cols:
#         lines.append(f"- {c}")
#     lines.append("### ROWS (all columns serialized per row)")

#     for i in range(take):
#         row = df.iloc[i]
#         kv_pairs = []
#         for c in ordered_cols:
#             val = norm_val(row.get(c, ""))
#             if val != "":
#                 safe_val = val.replace("|", "¦")
#                 kv_pairs.append(f"{c}={safe_val}")
#         if kv_pairs:
#             lines.append("ROW " + str(i + 1) + " | " + " | ".join(kv_pairs))

#     if take < total_rows:
#         lines.append(
#             f"... TRUNCATED: shown {take} of {total_rows} rows to keep context manageable."
#         )

#     return "\n".join(lines) if len(lines) > 0 else "No content found."


# def build_system_prompt(rs_context: str) -> str:
#     return (
#         "You are a helpful analytics assistant for Reporting Solutions.\n"
#         "Use ONLY the provided RS context when answering.\n"
#         "The context includes a SCHEMA (all column names) and ROWS, where every row serializes ALL columns as key=value pairs.\n"
#         "Guidance:\n"
#         "- When asked about a person, item, or any column, scan ROWS and filter by matching key=value.\n"
#         "- If multiple rows match, group or summarize clearly. If dates matter, state them explicitly.\n"
#         "- If data is truncated, say so and suggest refreshing with a larger row cap.\n"
#         "- If the answer is not present or unclear, say so and recommend next steps.\n\n"
#         f"{rs_context}\n\n"
#         "Answer clearly and concisely."
#     )


# def chat_once_anthropic(client: anthropic.Anthropic, messages: list, system_prompt: str) -> str:
#     user_messages = [msg for msg in messages if msg["role"] != "system"]
#     response = client.messages.create(
#         model="claude-3-5-haiku-latest",
#         max_tokens=4096,
#         system=system_prompt,
#         messages=user_messages,
#         temperature=0.2,
#     )
#     return response.content[0].text


# def list_sheet_names(xlsx_path: str) -> list[str]:
#     try:
#         with pd.ExcelFile(xlsx_path) as xf:
#             return xf.sheet_names
#     except Exception as e:
#         st.warning(f"Could not read workbook sheets from '{xlsx_path}': {e}")
#         return []


# def load_context_for_sheet(
#     xlsx_path: str,
#     sheet: str,
#     max_rows: int | None = MAX_ROWS,
# ) -> str:
#     return load_rs_context_from_excel(xlsx_path, sheet, max_rows=max_rows)


# def pick_default_sheet(xlsx_path: str, preferred: str | None) -> str:
#     sheets = list_sheet_names(xlsx_path)
#     if not sheets:
#         raise FileNotFoundError("No sheets found in the Excel file.")
#     if preferred and preferred in sheets:
#         return preferred
#     return sheets[0]


# def ensure_client():
#     if "client" in st.session_state:
#         return
#     with st.spinner("Connecting to Anthropic via TR platform..."):
#         try:
#             credentials = fetch_anthropic_credentials(workspace_id)
#             if "anthropic_api_key" not in credentials:
#                 raise RuntimeError("Anthropic API key missing from credential response.")
#             st.session_state["client"] = init_anthropic_client(credentials)
#         except Exception as exc:
#             st.session_state["client_error"] = str(exc)


# def ensure_workbook_state():
#     state = st.session_state
#     state.setdefault("excel_path", EXCEL_PATH)
#     state.setdefault("max_rows", MAX_ROWS)
#     state.setdefault("context_cache", {})
#     state.setdefault("messages", [])
#     state.setdefault("rs_context", "")
#     state.setdefault("system_prompt", "")
#     state.setdefault("force_reload", False)

#     if "active_sheet" not in state:
#         try:
#             state["active_sheet"] = pick_default_sheet(state["excel_path"], SHEET_NAME)
#             state["force_reload"] = True
#         except Exception as exc:
#             st.session_state["workbook_error"] = str(exc)


# def refresh_context(force: bool = False):
#     state = st.session_state
#     if "workbook_error" in state:
#         return
#     active_sheet = state.get("active_sheet")
#     if not active_sheet:
#         return
#     key = (active_sheet, state["max_rows"])
#     cache: dict[tuple[str, int | None], str] = state["context_cache"]
#     try:
#         if force or key not in cache:
#             with st.spinner(f"Loading data from sheet: {active_sheet}..."):
#                 cache[key] = load_context_for_sheet(
#                     state["excel_path"],
#                     active_sheet,
#                     max_rows=state["max_rows"],
#                 )
#         state["rs_context"] = cache[key]
#         state["system_prompt"] = build_system_prompt(state["rs_context"])
#         state["force_reload"] = False
#     except Exception as exc:
#         state["workbook_error"] = f"Failed to load sheet '{active_sheet}': {exc}"


# def maybe_reset_chat():
#     if st.session_state.get("reset_chat"):
#         st.session_state["messages"] = []
#         st.session_state["reset_chat"] = False


# def render_sidebar():
#     state = st.session_state
#     with st.sidebar:
#         st.image(LOGO_URL, use_container_width=True)
#         st.header("Configuration")
#         new_path = st.text_input("Workbook Path", value=state["excel_path"])
#         if new_path != state["excel_path"]:
#             state["excel_path"] = new_path
#             state["context_cache"] = {}
#             try:
#                 state["active_sheet"] = pick_default_sheet(new_path, SHEET_NAME)
#                 state["force_reload"] = True
#                 state["reset_chat"] = True
#             except Exception as exc:
#                 state["workbook_error"] = str(exc)

#         sheets = list_sheet_names(state["excel_path"])
#         if sheets:
#             if state.get("active_sheet") not in sheets:
#                 state["active_sheet"] = sheets[0]
#                 state["force_reload"] = True
#                 state["reset_chat"] = True
#             selected_sheet = st.selectbox(
#                 "Active Sheet",
#                 sheets,
#                 index=sheets.index(state["active_sheet"]) if state["active_sheet"] in sheets else 0,
#             )
#             if selected_sheet != state["active_sheet"]:
#                 state["active_sheet"] = selected_sheet
#                 state["force_reload"] = True
#                 state["reset_chat"] = True
#         else:
#             st.info("No sheets available in the current workbook.")

#         new_cap = st.number_input(
#             "Row Cap",
#             min_value=100,
#             max_value=10000,
#             step=50,
#             value=int(state["max_rows"]),
#         )
#         if new_cap != state["max_rows"]:
#             state["max_rows"] = int(new_cap)
#             state["force_reload"] = True
#             state["reset_chat"] = True

#         if st.button("Refresh Context"):
#             state["force_reload"] = True
#             state["reset_chat"] = True


# def render_chat(client: anthropic.Anthropic):
#     state = st.session_state
#     st.subheader("Conversation")
#     st.caption(f"Active sheet: {state.get('active_sheet', 'N/A')} | Row cap: {state.get('max_rows')}")

#     for msg in state["messages"]:
#         with st.chat_message(msg["role"]):
#             st.markdown(msg["content"])

#     prompt = st.chat_input("Ask about Reporting Solutions data")
#     if not prompt:
#         return

#     state["messages"].append({"role": "user", "content": prompt})
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     try:
#         with st.spinner("Thinking..."):
#             answer = chat_once_anthropic(
#                 client,
#                 state["messages"],
#                 state["system_prompt"],
#             )
#     except Exception as exc:
#         answer = f"Error calling Claude: {exc}"

#     if isinstance(answer, str) and (
#         "does not explicitly mention specific deadlines" in answer.lower()
#         or "no information available" in answer.lower()
#         or "not present in context" in answer.lower()
#         or "does not include explicit" in answer.lower()
#     ):
#         answer = (
#             "The data provided does not include explicit details for this query. "
#             "For better clarity on timelines or specifics, please reach out to "
#             "**Narendra**, **Vidur**, or the **Reporting Solutions Team**."
#         )

#     state["messages"].append({"role": "assistant", "content": answer})
#     with st.chat_message("assistant"):
#         st.markdown(answer)


# def main():
#     st.set_page_config(page_title="RS Chatbot — Claude", layout="wide")
#     st.title("Reporting Solutions Chatbot")
#     st.write("Powered by Claude 3.5 Haiku grounded on RS workbook context.")

#     ensure_client()
#     ensure_workbook_state()
#     render_sidebar()

#     if "client_error" in st.session_state:
#         st.error(f"Unable to initialize Anthropic client: {st.session_state['client_error']}")
#         st.stop()

#     if "workbook_error" in st.session_state:
#         st.error(st.session_state["workbook_error"])
#         st.stop()

#     if st.session_state.get("force_reload", False) or not st.session_state.get("rs_context"):
#         refresh_context(force=st.session_state.get("force_reload", False))

#     maybe_reset_chat()

#     st.success("Context ready. Start chatting below.")
    

#     client = st.session_state.get("client")
#     if not client:
#         st.error("Anthropic client unavailable.")
#         st.stop()

#     render_chat(client)


# if __name__ == "__main__":
#     main()

import json      
import os      
import re      
from typing import Optional, Tuple
      
import anthropic      
import pandas as pd      
import requests      
import streamlit as st    
import urllib3  
import openpyxl  # Add this import
    
# Disable SSL warnings for internal network    
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
      
# -------------------------------      
# USER CONFIG      
# -------------------------------      
# Primary operational workbook      
EXCEL_PATH_PRIMARY = r"RS Data for Report Bridge.xlsx"       
PRIMARY_DEFAULT_SHEET = "Sheet1"
      
# Secondary documentation workbook (used when status is very critical)      
EXCEL_PATH_DOCS = r"RS_Data Documentation Framework.xlsx"      
DOCS_DEFAULT_SHEET = "New Template"  # Fixed sheet name for critical reports
      
workspace_id = "NarendraTesto880"      
ANTHROPIC_TOKEN_URL = "https://aiplatform.gcs.int.thomsonreuters.com/v1/anthropic/token"      
MAX_ROWS = 1200      
LOGO_URL = r"tr_hrz_logo_rgb_color.png"      
SHOW_CONTEXT_SNAPSHOT = False
    
# Priority columns for New Template sheet (all 30 columns)    
NEW_TEMPLATE_PRIORITY_COLUMNS = [    
    "Report Name",    
    "Team Member",    
    "Primary Data Source",    
    "Secondary Data Source",    
    "Data Update Frequency",    
    "Key Metrics Included",    
    "Key Dimensions Included",    
    "Asset-Specific Calculation/Filters",    
    "Logic Description",    
    "Query/Script Location",    
    "Assumptions",    
    "Visualization Types",    
    "Layout and Structure",    
    "Axis Definitions / Units",    
    "Colour Coding / Formatting",    
    "Interactive Elements",    
    "Model Output Presentation",    
    "Data Quality Issues",    
    "Limitations",    
    "Edge Cases",    
    "Validation Steps",    
    "Date of Last Validation",    
    "How to interpret",    
    "Key Findings & Potential Insights",    
    "Actionable Takeaways",    
    "Contextual Considerations",    
    "Common Questions & Answers",    
    "Storytelling Guidance",    
    "Links to Related Assets",    
    "Links to Relevant Business Documentation"    
]
      
# -------------------------------      
# Anthropic helpers      
# -------------------------------      
def fetch_anthropic_credentials(workspace_id: str) -> dict:      
    payload = {"workspace_id": workspace_id}      
    try:    
        resp = requests.post(    
            ANTHROPIC_TOKEN_URL,     
            headers=None,     
            json=payload,    
            verify=False,  # Bypass SSL for internal TR network    
            timeout=30    
        )      
        resp.raise_for_status()      
        return json.loads(resp.content)    
    except requests.exceptions.SSLError as e:    
        st.error(f"SSL Error: {str(e)}\nEnsure you're connected to Thomson Reuters internal network or VPN.")    
        raise    
    except Exception as e:    
        st.error(f"Failed to fetch Anthropic credentials: {str(e)}")    
        raise
      
def init_anthropic_client(credentials: dict) -> anthropic.Anthropic:      
    return anthropic.Anthropic(api_key=credentials["anthropic_api_key"])
      
# -------------------------------      
# Excel / context utilities      
# -------------------------------      
def _norm_val(v) -> str:      
    if pd.isna(v):      
        return ""      
    s = str(v)      
    if not s:      
        return ""      
    s = s.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ").strip()      
    s = " ".join(s.split())      
    s = s.replace("\n", " ⏎ ")      
    return s
  
def extract_hyperlinks_from_excel(path: str, sheet_name: str) -> dict:  
    """  
    Extracts hyperlinks from Excel cells using openpyxl.  
    Returns a dictionary mapping (row, col) to hyperlink URL.  
    """  
    try:  
        wb = openpyxl.load_workbook(path, data_only=False)  
        sheet = wb[sheet_name]
          
        hyperlinks = {}  
        for row in sheet.iter_rows():  
            for cell in row:  
                if cell.hyperlink and cell.hyperlink.target:  
                    # Store hyperlink with cell coordinates  
                    hyperlinks[(cell.row, cell.column)] = {  
                        'url': cell.hyperlink.target,  
                        'text': str(cell.value) if cell.value else cell.hyperlink.target  
                    }  
        wb.close()  
        return hyperlinks  
    except Exception as e:  
        st.warning(f"Could not extract hyperlinks: {e}")  
        return {}
  
def convert_urls_to_markdown(text: str) -> str:
    """
    Converts plain URLs and UNC paths in text to markdown clickable links.
    Skips URLs already inside existing Markdown links to avoid nesting/breaking them.
    """
    import re
    
    # Updated pattern: Matches URLs NOT preceded by ]( (Markdown link syntax)
    # This prevents re-matching URLs inside [text](url)
    url_pattern = r'(?<!\]\()(?<!\)\()(?<!\)\s)(https?://[^\s\)\],]+|www\.[^\s\)\],]+|\\\\[^\s\)\],]+)'
    
    def replace_url(match):
        url = match.group(0)
        url = url.rstrip('.,;:!?')
        
        if url.startswith('www.'):
            url = 'https://' + url
            return f'[🔗 View Link]({url})'
        elif url.startswith('\\\\'):
            file_url = 'file:' + url.replace('\\', '/')
            return f'[📁 Open Document]({file_url})'
        elif 'sharepoint' in url.lower():
            return f'[📄 View in SharePoint]({url})'
        else:
            return f'[🔗 View Link]({url})'
    
    return re.sub(url_pattern, replace_url, text)
      
def list_sheet_names(xlsx_path: str) -> list:      
    try:      
        with pd.ExcelFile(xlsx_path) as xf:      
            return xf.sheet_names      
    except Exception as e:      
        st.warning(f"Could not read workbook sheets from '{xlsx_path}': {e}")      
        return []
    
def get_column_priority_list(sheet_name: str, is_docs_mode: bool) -> list:    
    """    
    Returns the appropriate column priority list based on sheet type.    
    """    
    if is_docs_mode and sheet_name == DOCS_DEFAULT_SHEET:    
        return NEW_TEMPLATE_PRIORITY_COLUMNS    
    else:    
        # Default priority for primary workbook    
        return [    
            "Team Member(s)",    
            "Team Members",    
            "Team Member",    
            "Name of Workflows/Processes/Dashboards/Reports",    
            "Active",    
            "EA Pillars",    
            "Segment L1",    
            "Criticality",    
            "Project, Recurring, Ad-hoc",    
            "Manual/Automated",    
            "Automation Status",    
            "Status",    
            "Name",    
            "Date",    
        ]
      
def load_rs_context_from_excel(      
    path: str,      
    sheet_name: str,      
    max_rows: Optional[int] = 1200,      
    always_first: Optional[list] = None,    
    is_docs_mode: bool = False,    
) -> str:      
    import numpy as np
      
    # First, extract hyperlinks using openpyxl  
    hyperlinks = extract_hyperlinks_from_excel(path, sheet_name)
      
    # Then read the data with pandas  
    df = pd.read_excel(path, sheet_name=sheet_name, dtype=str, engine="openpyxl")      
    df = df.replace({np.nan: ""})      
    df = df[~(df.apply(lambda r: all((str(x) == "" for x in r)), axis=1))]      
    cols = list(df.columns)
      
    total_rows = len(df)      
    take = total_rows if (not max_rows or max_rows <= 0) else min(total_rows, max_rows)
      
    # Use appropriate column priority based on sheet type    
    if always_first is None:    
        always_first = get_column_priority_list(sheet_name, is_docs_mode)
        
    canon_first = {c.lower().strip() for c in always_first}
      
    # Match columns case-insensitively with flexible spacing    
    first = []    
    for priority_col in always_first:    
        for actual_col in cols:    
            if actual_col.lower().strip() == priority_col.lower().strip():    
                if actual_col not in first:    
                    first.append(actual_col)    
                break
        
    rest = [c for c in cols if c not in first]      
    ordered_cols = first + rest
      
    lines = []      
    lines.append(      
        f"Reporting Solutions Context — workbook: {os.path.basename(path)} — sheet: {sheet_name}"      
    )
        
    if is_docs_mode and sheet_name == DOCS_DEFAULT_SHEET:    
        lines.append("\n### DOCUMENTATION FRAMEWORK - VERY CRITICAL REPORTS")    
        lines.append("This sheet contains comprehensive documentation for critical reports including:")    
        lines.append("- Report specifications and data sources")    
        lines.append("- Calculation logic and assumptions")    
        lines.append("- Visualization details and interpretations")    
        lines.append("- Data quality, limitations, and validation")    
        lines.append("- Key insights and actionable takeaways")    
        lines.append("")
        
    lines.append("### SCHEMA (All Available Columns)")      
    for i, c in enumerate(ordered_cols, 1):      
        lines.append(f"{i}. {c}")
        
    lines.append("")    
    lines.append("### ROWS (all columns serialized per row)")
      
    # Create column index mapping for hyperlink lookup  
    col_to_idx = {col: idx for idx, col in enumerate(df.columns)}
      
    for i in range(take):      
        row = df.iloc[i]      
        kv_pairs = []      
        for c in ordered_cols:      
            val = _norm_val(row.get(c, ""))    
              
            # Check if this cell has a hyperlink  
            # Excel row is i+2 (header is row 1, data starts at row 2)  
            # Excel column is col_to_idx[c]+1 (Excel is 1-indexed)  
            excel_row = i + 2  
            excel_col = col_to_idx.get(c, -1) + 1
              
            if (excel_row, excel_col) in hyperlinks:  
                hyperlink_info = hyperlinks[(excel_row, excel_col)]  
                # Format as markdown link  
                val = f"[{hyperlink_info['text']}]({hyperlink_info['url']})"
              
            if val != "":      
                safe_val = val.replace("|", "¦")      
                kv_pairs.append(f"{c}={safe_val}")      
        if kv_pairs:      
            lines.append("ROW " + str(i + 1) + " | " + " | ".join(kv_pairs))
      
    if take < total_rows:      
        lines.append(      
            f"... TRUNCATED: shown {take} of {total_rows} rows to keep context manageable."      
        )      
    return "\n".join(lines) if len(lines) > 0 else "No content found."
      
def build_system_prompt(rs_context: str, is_docs_mode: bool = False) -> str:      
    base_instruction = (    
        "You are a helpful analytics assistant for Reporting Solutions.\n"      
        "Use ONLY the provided RS context when answering.\n"      
        "The context includes a SCHEMA (all column names) and ROWS, where every row serializes ALL columns as key=value pairs.\n"      
    )
        
    if is_docs_mode:    
        base_instruction += (    
            "\n**IMPORTANT**: You are currently viewing the Documentation Framework (New Template sheet) for VERY CRITICAL reports.\n\n"    
            "This comprehensive documentation includes 30 detailed columns:\n\n"    
            "**📋 Report Specifications:**\n"    
            "• Report Name, Team Member, Primary Data Source, Secondary Data Source, Data Update Frequency\n\n"    
            "**📊 Metrics & Dimensions:**\n"    
            "• Key Metrics Included, Key Dimensions Included\n\n"    
            "**⚙️ Technical Details:**\n"    
            "• Asset-Specific Calculation/Filters, Logic Description, Query/Script Location\n\n"    
            "**✓ Assumptions & Validation:**\n"    
            "• Assumptions, Validation Steps, Date of Last Validation\n\n"    
            "**📈 Visualization:**\n"    
            "• Visualization Types, Layout and Structure, Axis Definitions / Units\n"    
            "• Colour Coding / Formatting, Interactive Elements, Model Output Presentation\n\n"    
            "**⚠️ Quality & Limitations:**\n"    
            "• Data Quality Issues, Limitations, Edge Cases\n\n"    
            "**💡 Insights & Interpretation:**\n"    
            "• How to interpret, Key Findings & Potential Insights, Actionable Takeaways\n\n"    
            "**📚 Context & Guidance:**\n"    
            "• Contextual Considerations, Common Questions & Answers, Storytelling Guidance\n\n"    
            "**🔗 References:**\n"    
            "• Links to Related Assets, Links to Relevant Business Documentation\n\n"    
            "When answering questions about critical reports:\n"    
            "- Provide comprehensive information from ALL relevant columns\n"    
            "- Include technical details, business context, and actionable insights\n"    
            "- Reference data quality issues and limitations when relevant\n"    
            "- Guide users on how to interpret the information correctly\n"    
            "- Mention validation steps and dates when available\n"    
            "- Suggest related assets or documentation when applicable\n"    
            "- Use storytelling guidance to present information clearly\n\n"    
        )
        
    base_instruction += (    
        "Guidance:\n"      
        "- When asked about a person, report, or any column, scan ROWS and filter by matching key=value.\n"      
        "- Pay special attention to ALL 30 columns in the schema - each contains valuable information.\n"    
        "- If multiple rows match, group or summarize clearly. If dates matter, state them explicitly.\n"      
        "- For critical reports, provide comprehensive answers covering technical, business, and operational aspects.\n"    
        "- Always check for: data quality issues, limitations, edge cases, and validation information.\n"    
        "- If data is truncated, say so and suggest refreshing with a larger row cap.\n"      
        "- If the answer is not present or unclear, say so and recommend next steps.\n\n"
          
        # **URL FORMATTING INSTRUCTIONS**  
        "**IMPORTANT - Hyperlink Handling:**\n"  
        "- The context data includes hyperlinks formatted as markdown: [Link Text](URL)\n"  
        "- When mentioning links from 'Links to Related Assets' or similar columns, ALWAYS preserve the markdown format\n"  
        "- Simply include the markdown link as-is in your response: [Dashboard Name](URL)\n"  
        "- For multiple links, list each on a separate line with a bullet point\n"  
        "- Example: When you see 'Links to Related Assets=[ODDI Cash Dashboard](https://powerbi.com/...)', include it as:\n"  
        "  - [ODDI Cash Dashboard](https://powerbi.com/...)\n\n"
          
        f"{rs_context}\n\n"      
        "Answer clearly, comprehensively, and concisely. Always preserve hyperlink markdown formatting."      
    )    
    return base_instruction
      
def chat_once_anthropic(client: anthropic.Anthropic, messages: list, system_prompt: str) -> str:      
    user_messages = [msg for msg in messages if msg["role"] != "system"]      
    response = client.messages.create(      
        model="claude-3-5-haiku-latest",      
        max_tokens=4096,      
        system=system_prompt,      
        messages=user_messages,      
        temperature=0.2,      
    )      
    return response.content[0].text
      
# -------------------------------      
# Status-aware workbook routing      
# -------------------------------      
def detect_very_critical(path: str, sheet_name: str, sample_rows: int = 500) -> bool:      
    """      
    Checks if the active sheet has a column named 'Status' or 'Criticality' and whether any      
    of the first `sample_rows` rows contain value 'Very Critical' (case-insensitive).      
    """      
    try:      
        df = pd.read_excel(path, sheet_name=sheet_name, dtype=str, engine="openpyxl")      
    except Exception:      
        return False
      
    col = None    
    if "Status" in df.columns:      
        col = "Status"    
    elif "Criticality" in df.columns:    
        col = "Criticality"    
    else:    
        alt_cols = [c for c in df.columns if c.strip().lower() in {"status", "criticality", "severity"}]      
        if alt_cols:      
            col = alt_cols[0]      
        else:      
            return False
      
    series = df[col].fillna("").astype(str).str.strip()      
    series = series.head(sample_rows)      
    return series.str.contains(r"^very\s*critical$", flags=re.IGNORECASE, regex=True).any()
    
def detect_very_critical_in_query(query: str) -> bool:    
    """    
    Detects if the user query is asking about very critical or high critical reports.    
    """    
    query_lower = query.lower()    
    critical_keywords = [    
        "very critical",    
        "very high critical",    
        "high critical",    
        "most critical",    
        "highest priority",    
        "critical report",    
        "critical workflow",    
        "critical dashboard",    
        "critical process"    
    ]    
    return any(keyword in query_lower for keyword in critical_keywords)
      
def pick_default_sheet(xlsx_path: str, preferred: Optional[str]) -> str:      
    sheets = list_sheet_names(xlsx_path)      
    if not sheets:      
        raise FileNotFoundError(f"No sheets found in the Excel file: {xlsx_path}")      
    if preferred and preferred in sheets:      
        return preferred      
    return sheets[0]
      
# -------------------------------      
# Streamlit state mgmt      
# -------------------------------      
def ensure_client():      
    if "client" in st.session_state:      
        return      
    with st.spinner("Connecting to Anthropic via TR platform..."):      
        try:      
            credentials = fetch_anthropic_credentials(workspace_id)      
            if "anthropic_api_key" not in credentials:      
                raise RuntimeError("Anthropic API key missing from credential response.")      
            st.session_state["client"] = init_anthropic_client(credentials)      
        except Exception as exc:      
            st.session_state["client_error"] = str(exc)
      
def ensure_workbook_state():      
    state = st.session_state      
    state.setdefault("excel_path_primary", EXCEL_PATH_PRIMARY)      
    state.setdefault("excel_path_docs", EXCEL_PATH_DOCS)
      
    state.setdefault("primary_sheet", None)      
    state.setdefault("docs_sheet", DOCS_DEFAULT_SHEET)  # Fixed to "New Template"
      
    state.setdefault("active_book", "primary")      
    state.setdefault("active_sheet", None)
      
    state.setdefault("max_rows", MAX_ROWS)      
    state.setdefault("context_cache", {})      
    state.setdefault("messages", [])      
    state.setdefault("rs_context", "")      
    state.setdefault("system_prompt", "")      
    state.setdefault("force_reload", False)      
    state.setdefault("reset_chat", False)    
    state.setdefault("query_triggered_docs", False)
      
    try:      
        if state["primary_sheet"] is None:      
            state["primary_sheet"] = pick_default_sheet(state["excel_path_primary"], PRIMARY_DEFAULT_SHEET)  
            
        # Validate that "New Template" sheet exists in docs workbook    
        docs_sheets = list_sheet_names(state["excel_path_docs"])    
        if DOCS_DEFAULT_SHEET not in docs_sheets:    
            st.warning(f"Sheet '{DOCS_DEFAULT_SHEET}' not found in documentation workbook. Available sheets: {', '.join(docs_sheets)}")    
            if docs_sheets:    
                state["docs_sheet"] = docs_sheets[0]    
        else:    
            state["docs_sheet"] = DOCS_DEFAULT_SHEET
                
    except Exception as exc:      
        st.session_state["workbook_error"] = str(exc)      
        return
      
    if state["active_sheet"] is None:      
        state["active_sheet"] = state["primary_sheet"]      
        state["active_book"] = "primary"      
        state["force_reload"] = True
      
def select_current_book_and_sheet(user_query: Optional[str] = None) -> Tuple[str, str, bool]:      
    """      
    Chooses which workbook to use based on:    
    1. Manual override (force_docs_toggle)    
    2. User query containing "very critical" keywords    
          
    Returns: (path, sheet, is_docs_mode)    
    """      
    state = st.session_state      
    primary_path = state["excel_path_primary"]      
    primary_sheet = state["primary_sheet"]
      
    docs_path = state["excel_path_docs"]      
    docs_sheet = state["docs_sheet"]
      
    # Check for manual override      
    if state.get("force_docs_toggle", False):      
        state["active_book"] = "docs"      
        state["active_sheet"] = docs_sheet      
        return docs_path, docs_sheet, True
        
    # Check if user query mentions very critical    
    if user_query and detect_very_critical_in_query(user_query):    
        state["active_book"] = "docs"      
        state["active_sheet"] = docs_sheet    
        state["query_triggered_docs"] = True    
        return docs_path, docs_sheet, True
    else:    
        state["active_book"] = "primary"        
        state["active_sheet"] = primary_sheet        
        state["query_triggered_docs"] = False      
        return primary_path, primary_sheet, False
      
def refresh_context(force: bool = False, user_query: Optional[str] = None):      
    state = st.session_state      
    if "workbook_error" in state:      
        return
      
    path, sheet, is_docs = select_current_book_and_sheet(user_query)      
    key = (path, sheet, state["max_rows"], is_docs)      
    cache = state["context_cache"]      
    try:      
        if force or key not in cache:      
            with st.spinner(f"Loading data from: {os.path.basename(path)} → {sheet}..."):      
                cache[key] = load_rs_context_from_excel(      
                    path,      
                    sheet,      
                    max_rows=state["max_rows"],    
                    is_docs_mode=is_docs,    
                )      
        state["rs_context"] = cache[key]      
        state["system_prompt"] = build_system_prompt(state["rs_context"], is_docs)      
        state["force_reload"] = False      
    except Exception as exc:      
        state["workbook_error"] = f"Failed to load sheet '{sheet}' from '{path}': {exc}"
      
def maybe_reset_chat():      
    if st.session_state.get("reset_chat"):      
        st.session_state["messages"] = []      
        st.session_state["reset_chat"] = False
      
# -------------------------------      
# Sidebar      
# -------------------------------      
def render_sidebar():      
    state = st.session_state      
    with st.sidebar:      
        if os.path.isfile(LOGO_URL):      
            st.image(LOGO_URL, use_container_width=True)      
        st.header("Configuration")
      
        # Primary workbook path      
        new_primary = st.text_input("Primary Workbook Path", value=state["excel_path_primary"])      
        if new_primary != state["excel_path_primary"]:      
            state["excel_path_primary"] = new_primary      
            state["primary_sheet"] = pick_default_sheet(new_primary, PRIMARY_DEFAULT_SHEET)      
            state["force_reload"] = True      
            state["reset_chat"] = True
      
        # Docs workbook path      
        new_docs = st.text_input("Documentation Workbook Path", value=state["excel_path_docs"])      
        if new_docs != state["excel_path_docs"]:      
            state["excel_path_docs"] = new_docs      
            docs_sheets = list_sheet_names(new_docs)    
            if DOCS_DEFAULT_SHEET in docs_sheets:    
                state["docs_sheet"] = DOCS_DEFAULT_SHEET    
            else:    
                st.warning(f"Sheet '{DOCS_DEFAULT_SHEET}' not found. Using first available sheet.")    
                state["docs_sheet"] = docs_sheets[0] if docs_sheets else None    
            state["force_reload"] = True      
            state["reset_chat"] = True
      
        # Sheet selectors      
        primary_sheets = list_sheet_names(state["excel_path_primary"])      
        docs_sheets = list_sheet_names(state["excel_path_docs"])
      
        st.divider()      
        st.caption("Primary workbook sheets")      
        if primary_sheets:      
            sel_primary = st.selectbox(      
                "Primary Active Sheet",      
                primary_sheets,      
                index=primary_sheets.index(state["primary_sheet"]) if state["primary_sheet"] in primary_sheets else 0,      
            )      
            if sel_primary != state["primary_sheet"]:      
                state["primary_sheet"] = sel_primary      
                state["force_reload"] = True      
                state["reset_chat"] = True
      
        st.caption(f"Documentation workbook - Fixed Sheet: **{DOCS_DEFAULT_SHEET}**")      
        if docs_sheets:    
            if DOCS_DEFAULT_SHEET in docs_sheets:    
                st.success(f"✓ Using: **{DOCS_DEFAULT_SHEET}** (30 comprehensive columns)")    
                with st.expander("📋 View All 30 New Template Columns"):    
                    st.markdown("**📋 Report Specifications:**")    
                    st.write("• Report Name, Team Member")    
                    st.write("• Primary Data Source, Secondary Data Source")    
                    st.write("• Data Update Frequency")
                        
                    st.markdown("**📊 Metrics & Dimensions:**")    
                    st.write("• Key Metrics Included")    
                    st.write("• Key Dimensions Included")
                        
                    st.markdown("**⚙️ Technical Specifications:**")    
                    st.write("• Asset-Specific Calculation/Filters")    
                    st.write("• Logic Description")    
                    st.write("• Query/Script Location")
                        
                    st.markdown("**✓ Quality & Validation:**")    
                    st.write("• Assumptions")    
                    st.write("• Validation Steps, Date of Last Validation")    
                    st.write("• Data Quality Issues, Limitations, Edge Cases")
                        
                    st.markdown("**📈 Visualization:**")    
                    st.write("• Visualization Types, Layout and Structure")    
                    st.write("• Axis Definitions / Units")    
                    st.write("• Colour Coding / Formatting")    
                    st.write("• Interactive Elements, Model Output Presentation")
                        
                    st.markdown("**💡 Insights & Guidance:**")    
                    st.write("• How to interpret")    
                    st.write("• Key Findings & Potential Insights")    
                    st.write("• Actionable Takeaways")    
                    st.write("• Contextual Considerations")    
                    st.write("• Common Questions & Answers")    
                    st.write("• Storytelling Guidance")
                        
                    st.markdown("**🔗 References:**")    
                    st.write("• Links to Related Assets")    
                    st.write("• Links to Relevant Business Documentation")
                        
                state["docs_sheet"] = DOCS_DEFAULT_SHEET    
            else:    
                st.error(f"'{DOCS_DEFAULT_SHEET}' not found in documentation workbook!")    
                sel_docs = st.selectbox(      
                    "Docs Active Sheet (Fallback)",      
                    docs_sheets,      
                    index=docs_sheets.index(state["docs_sheet"]) if state["docs_sheet"] in docs_sheets else 0,      
                )      
                if sel_docs != state["docs_sheet"]:      
                    state["docs_sheet"] = sel_docs      
                    state["force_reload"] = True      
                    state["reset_chat"] = True
      
        st.divider()      
        new_cap = st.number_input(      
            "Row Cap",      
            min_value=100,      
            max_value=10000,      
            step=50,      
            value=int(state["max_rows"]),      
        )      
        if new_cap != state["max_rows"]:      
            state["max_rows"] = int(new_cap)      
            state["force_reload"] = True      
            state["reset_chat"] = True
      
        if st.button("Refresh Context"):      
            state["force_reload"] = True      
            state["reset_chat"] = True
      
        st.checkbox(      
            "Force use Documentation workbook (override auto-detection)",      
            value=state.get("force_docs_toggle", False),      
            key="force_docs_toggle",      
            help=f"If checked, always use the documentation workbook '{DOCS_DEFAULT_SHEET}' sheet with all 30 columns regardless of status or query."      
        )
      
# -------------------------------      
# Chat UI      
# -------------------------------      
def render_chat(client: anthropic.Anthropic):
    state = st.session_state
    active_book_label = "Documentation (New Template - 30 Columns)" if state["active_book"] == "docs" else "Primary"
    st.subheader("Conversation")
    st.caption(
        f"Active book: {active_book_label} | "
        f"Workbook: {os.path.basename(state['excel_path_docs'] if state['active_book']=='docs' else state['excel_path_primary'])} | "
        f"Sheet: {state.get('active_sheet', 'N/A')} | Row cap: {state.get('max_rows')}"
    )
    
    # Show banner when status or query caused a switch
    try:
        if state["active_book"] == "docs":
            if state.get("query_triggered_docs"):
                st.info(f"🔍 Query detected **Very Critical** keywords — switched to Documentation workbook (**{DOCS_DEFAULT_SHEET}** sheet with 30 comprehensive columns) automatically.")
    except Exception:
        pass
    
    # Display chat history with selective URL conversion
    for msg in state["messages"]:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                # Trust Claude's Markdown for assistant responses; only apply converter if no existing links detected
                content = msg["content"]
                if "](http" not in content and "](file:" not in content:  # Quick check for existing Markdown links
                    content = convert_urls_to_markdown(content)
                st.markdown(content, unsafe_allow_html=True)
            else:
                # User messages: Always convert plain URLs
                formatted_content = convert_urls_to_markdown(msg["content"])
                st.markdown(formatted_content, unsafe_allow_html=True)
    
    prompt = st.chat_input("Ask about Reporting Solutions data")
    if not prompt:
        return
        
    # Refresh context based on current query (will select workbook/sheet accordingly and load if needed)
    refresh_context(user_query=prompt)
    
    state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        # Convert URLs in new user message
        formatted_prompt = convert_urls_to_markdown(prompt)
        st.markdown(formatted_prompt, unsafe_allow_html=True)
    
    try:
        with st.spinner("Thinking..."):
            answer = chat_once_anthropic(
                client,
                state["messages"],
                state["system_prompt"],
            )
    except Exception as exc:
        answer = f"Error calling Claude: {exc}"
    
    # Friendly fallback for missing specifics
    if isinstance(answer, str) and (
        "does not explicitly mention specific deadlines" in answer.lower()
        or "no information available" in answer.lower()
        or "not present in context" in answer.lower()
        or "does not include explicit" in answer.lower()
    ):
        answer = (
            "The data provided does not include explicit details for this query. "
            "For better clarity on timelines or specifics, please reach out to "
            "**Narendra**, **Vidur**, or the **Reporting Solutions Team**."
        )
    
    state["messages"].append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        # Selective conversion for new assistant response
        formatted_answer = answer
        if "](http" not in answer and "](file:" not in answer:  # Skip if already has Markdown links
            formatted_answer = convert_urls_to_markdown(answer)
        st.markdown(formatted_answer, unsafe_allow_html=True)
      
# -------------------------------      
# Main      
# -------------------------------      
def main():      
    st.set_page_config(page_title="RS Chatbot — Claude", layout="wide")      
    st.title("Reporting Solutions - DataDoc AI Agent")      
    st.write(f"Powered by Claude 3.5 Haiku, grounded on RS workbook context (auto-switches to **{DOCS_DEFAULT_SHEET}** sheet with 30 comprehensive columns for Very Critical reports).")
      
    ensure_client()      
    ensure_workbook_state()      
    render_sidebar()
      
    if "client_error" in st.session_state:      
        st.error(f"Unable to initialize Anthropic client: {st.session_state['client_error']}")      
        st.stop()
      
    if "workbook_error" in st.session_state:      
        st.error(st.session_state["workbook_error"])      
        st.stop()
      
    # Manual override to force docs workbook      
    if st.session_state.get("force_docs_toggle", False):      
        st.session_state["active_book"] = "docs"      
        st.session_state["active_sheet"] = st.session_state["docs_sheet"]      
        st.session_state["force_reload"] = True
      
    if st.session_state.get("force_reload", False) or not st.session_state.get("rs_context"):      
        refresh_context(force=st.session_state.get("force_reload", False))
      
    maybe_reset_chat()
      
    if "rs_context" not in st.session_state or not st.session_state["rs_context"]:      
        st.warning("Context not loaded. Please check your workbook configuration.")      
        st.stop()
      
    st.success("Context ready. Start chatting below.")      
    client = st.session_state.get("client")      
    if not client:      
        st.error("Anthropic client unavailable.")      
        st.stop()
      
    render_chat(client)
      
if __name__ == "__main__":      
    main()  