import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import os
import io

# --- Page Setup ---
st.set_page_config(
    page_title="EDMS | Enterprise Document Management",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint URL
API_URL = os.getenv("API_URL", "http://localhost:8000")

# --- Custom Styling for Premium Aesthetics ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    /* Main App Customization */
    * {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Gradient Header Background */
    .header-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;
    }
    .header-container::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 70%);
        pointer-events: none;
    }
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-subtitle {
        font-size: 1.1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
        font-weight: 300;
    }
    
    /* Glassmorphism Metric Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-align: center;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.03);
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 40px rgba(42, 82, 152, 0.15);
        border-color: rgba(42, 82, 152, 0.4);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #2a5298;
        margin-bottom: 0.2rem;
    }
    .metric-label {
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #64748b;
        font-weight: 600;
    }
    
    /* Clean Cards for lists */
    .list-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem;
        border: 1px solid #e2e8f0;
        margin-bottom: 1rem;
        transition: transform 0.2s ease;
    }
    .list-card:hover {
        transform: scale(1.005);
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    </style>
""", unsafe_allow_html=True)

# Helper function to convert size
def format_size(bytes_size):
    if bytes_size < 1024:
        return f"{bytes_size} B"
    elif bytes_size < 1024 * 1024:
        return f"{bytes_size / 1024:.1f} KB"
    else:
        return f"{bytes_size / (1024 * 1024):.1f} MB"

# Initialize Session State
if "token" not in st.session_state:
    st.session_state["token"] = None
if "username" not in st.session_state:
    st.session_state["username"] = None
if "role" not in st.session_state:
    st.session_state["role"] = None

# API Helper functions
def get_auth_headers():
    return {"Authorization": f"Bearer {st.session_state['token']}"}

def api_post(endpoint, json_data=None, data=None, files=None):
    try:
        headers = get_auth_headers() if st.session_state["token"] else {}
        resp = requests.post(f"{API_URL}{endpoint}", json=json_data, data=data, files=files, headers=headers)
        return resp
    except requests.exceptions.ConnectionError:
        st.error("🔌 Unable to connect to backend API server. Is FastAPI running on port 8000?")
        return None

def api_get(endpoint, params=None):
    try:
        headers = get_auth_headers() if st.session_state["token"] else {}
        resp = requests.get(f"{API_URL}{endpoint}", params=params, headers=headers)
        return resp
    except requests.exceptions.ConnectionError:
        st.error("🔌 Unable to connect to backend API server. Is FastAPI running on port 8000?")
        return None

def api_put(endpoint, json_data=None):
    try:
        headers = get_auth_headers() if st.session_state["token"] else {}
        resp = requests.put(f"{API_URL}{endpoint}", json=json_data, headers=headers)
        return resp
    except requests.exceptions.ConnectionError:
        st.error("🔌 Unable to connect to backend API server. Is FastAPI running on port 8000?")
        return None

def api_delete(endpoint):
    try:
        headers = get_auth_headers() if st.session_state["token"] else {}
        resp = requests.delete(f"{API_URL}{endpoint}", headers=headers)
        return resp
    except requests.exceptions.ConnectionError:
        st.error("🔌 Unable to connect to backend API server. Is FastAPI running on port 8000?")
        return None

# --- Sidebar Navigation ---
st.sidebar.markdown(f"""
    <div style='text-align: center; padding-bottom: 1rem;'>
        <h2 style='margin:0; color:#1e3c72;'>📁 EDMS Hub</h2>
        <span style='font-size: 0.85rem; color:#64748b;'>Enterprise Document Center</span>
    </div>
""", unsafe_allow_html=True)

if st.session_state["token"]:
    st.sidebar.markdown(f"""
        <div style='background: #f1f5f9; padding: 1rem; border-radius: 10px; margin-bottom: 1.5rem; border: 1px solid #cbd5e1;'>
            <p style='margin:0; font-size:0.8rem; color:#64748b;'>CURRENT USER</p>
            <p style='margin:0; font-weight:600; font-size:1.1rem; color:#0f172a;'>@{st.session_state['username']}</p>
            <span style='background:#1e3c72; color:white; font-size:0.7rem; padding: 2px 8px; border-radius: 99px; text-transform:uppercase;'>{st.session_state['role']}</span>
        </div>
    """, unsafe_allow_html=True)
    
    pages = ["Dashboard", "Document Explorer", "Upload Center", "Version Control", "Search Hub"]
    if st.session_state["role"] == "admin":
        pages.append("Admin Control")
        
    choice = st.sidebar.radio("Navigate", pages)
    
    if st.sidebar.button("Logout", use_container_width=True, type="secondary"):
        st.session_state["token"] = None
        st.session_state["username"] = None
        st.session_state["role"] = None
        st.rerun()
else:
    choice = st.sidebar.radio("Access Control", ["Login", "Register"])


# --- Page Routing ---

# 1. LOGIN PAGE
if choice == "Login":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Welcome Back</h1>
            <p class="header-subtitle">Access your enterprise document management dashboard secure workspace.</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Sign In")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Authenticate", type="primary", use_container_width=True):
            if username and password:
                resp = api_post("/login", json_data={"username": username.strip(), "password": password.strip()})
                if resp and resp.status_code == 200:
                    data = resp.json()
                    st.session_state["token"] = data["access_token"]
                    st.session_state["username"] = data["username"]
                    st.session_state["role"] = data["role"]
                    st.success("Successfully logged in!")
                    st.rerun()
                elif resp is not None:
                    st.error(resp.json().get("detail", "Failed to login. Please check details."))
            else:
                st.warning("Please fill in both username and password fields.")

# 2. REGISTER PAGE
elif choice == "Register":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Create Account</h1>
            <p class="header-subtitle">Join the Enterprise Document Management System.</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Register")
        new_username = st.text_input("Username")
        new_email = st.text_input("Email Address")
        new_password = st.text_input("Password", type="password")
        role = st.selectbox("Assign Role", ["employee", "admin"])
        
        if st.button("Register User", type="primary", use_container_width=True):
            if new_username and new_email and new_password:
                resp = api_post("/register", json_data={
                    "username": new_username.strip(),
                    "email": new_email.strip(),
                    "password": new_password.strip(),
                    "role": role
                })
                if resp and resp.status_code == 201:
                    st.success("Registration successful! Proceed to Login from the sidebar.")
                elif resp is not None:
                    st.error(resp.json().get("detail", "Registration failed. Try again."))
            else:
                st.warning("Please fill out all fields.")

# 3. DASHBOARD PAGE
elif choice == "Dashboard":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Organization Metrics</h1>
            <p class="header-subtitle">Overview of files, capacity, and employee engagement.</p>
        </div>
    """, unsafe_allow_html=True)
    
    resp = api_get("/dashboard")
    if resp and resp.status_code == 200:
        data = resp.json()
        
        # Grid Cards
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data['total_users']}</div>
                    <div class="metric-label">Total Users</div>
                </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data['total_documents']}</div>
                    <div class="metric-label">Documents Indexed</div>
                </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{format_size(data['total_storage_bytes'])}</div>
                    <div class="metric-label">Storage Occupied</div>
                </div>
            """, unsafe_allow_html=True)
            
        st.write("---")
        
        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("🕒 Recent File Uploads")
            if data["recent_uploads"]:
                df_rec = pd.DataFrame(data["recent_uploads"])
                # format dates
                df_rec["upload_date"] = pd.to_datetime(df_rec["upload_date"]).dt.strftime('%Y-%m-%d %H:%M')
                df_rec.columns = ["Filename", "Uploader", "Timestamp"]
                st.dataframe(df_rec, use_container_width=True, hide_index=True)
            else:
                st.info("No documents uploaded yet.")
                
        with col_right:
            st.subheader("🔥 Top Uploader Activity")
            if data["most_active_users"]:
                df_act = pd.DataFrame(data["most_active_users"])
                df_act.columns = ["Username", "Files Uploaded"]
                st.dataframe(df_act, use_container_width=True, hide_index=True)
            else:
                st.info("No activity metrics available.")

# 4. DOCUMENT EXPLORER PAGE
elif choice == "Document Explorer":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Document Workspace</h1>
            <p class="header-subtitle">Search, rename, download, and delete archived materials.</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Get all documents
    resp = api_get("/documents")
    if resp and resp.status_code == 200:
        docs = resp.json()
        if not docs:
            st.info("No documents uploaded in your workspace.")
        else:
            for doc in docs:
                with st.container():
                    st.markdown(f"""
                        <div class="list-card">
                            <span style="font-size:1.4rem;">📄</span> <strong>{doc['filename']}</strong> 
                            <span style="margin-left:15px; color:#64748b; font-size:0.85rem;">Format: {doc['filetype'].upper()} | Size: {format_size(doc['filesize'])} | Version: v{doc['current_version']}</span>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    c1, c2, c3, c4 = st.columns([1, 1.5, 1, 4])
                    
                    # Download File Button
                    with c1:
                        dl_resp = api_get(f"/documents/{doc['id']}/download")
                        if dl_resp and dl_resp.status_code == 200:
                            st.download_button(
                                label="📥 Download",
                                data=dl_resp.content,
                                file_name=doc['filename'],
                                key=f"dl_{doc['id']}"
                            )
                    
                    # Rename Document Form
                    with c2:
                        with st.popover("✏️ Rename"):
                            new_name = st.text_input("New Name", value=doc['filename'], key=f"name_{doc['id']}")
                            if st.button("Save", key=f"save_{doc['id']}"):
                                if new_name:
                                    ren_resp = api_put(f"/documents/{doc['id']}", json_data={"filename": new_name})
                                    if ren_resp and ren_resp.status_code == 200:
                                        st.success("Renamed!")
                                        st.rerun()
                                    elif ren_resp is not None:
                                        st.error("Failed to rename.")
                    
                    # Delete Document
                    with c3:
                        if st.button("🗑️ Delete", key=f"del_{doc['id']}", type="secondary"):
                            del_resp = api_delete(f"/documents/{doc['id']}")
                            if del_resp and del_resp.status_code == 204:
                                st.success("Deleted!")
                                st.rerun()
                            elif del_resp is not None:
                                st.error("Access Denied.")
                    
                    st.markdown("<div style='margin-bottom:20px;'></div>", unsafe_allow_html=True)

# 5. UPLOAD CENTER PAGE
elif choice == "Upload Center":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Upload Hub</h1>
            <p class="header-subtitle">Upload new assets to the enterprise document system index.</p>
        </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Select Document (PDF, DOCX, DOC, TXT)", type=["pdf", "docx", "doc", "txt"])
    
    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        if st.button("Commit Upload to Archive", type="primary"):
            files = {"file": (uploaded_file.name, file_bytes, uploaded_file.type)}
            resp = api_post("/documents/upload", files=files)
            if resp and resp.status_code == 201:
                st.success(f"Successfully uploaded: {uploaded_file.name}")
            elif resp is not None:
                st.error(resp.json().get("detail", "Failed to upload file."))

# 6. VERSION CONTROL PAGE
elif choice == "Version Control":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Document Version History</h1>
            <p class="header-subtitle">Review previous states, download historic copies, or roll back edits.</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Retrieve documents list to select
    resp = api_get("/documents")
    if resp and resp.status_code == 200:
        docs = resp.json()
        if not docs:
            st.info("No documents found to track versioning.")
        else:
            doc_map = {doc['filename']: doc['id'] for doc in docs}
            selected_doc_name = st.selectbox("Select Document", list(doc_map.keys()))
            selected_doc_id = doc_map[selected_doc_name]
            
            st.write("---")
            
            # Sub-layouts for Version Actions
            col_left, col_right = st.columns([2, 1])
            
            with col_left:
                st.subheader("📚 Historic Version Iterations")
                v_resp = api_get(f"/documents/{selected_doc_id}/versions")
                if v_resp and v_resp.status_code == 200:
                    versions = v_resp.json()
                    
                    for v in versions:
                        # Version card representation
                        c_ver, c_act_dl, c_act_rst = st.columns([3, 1, 1])
                        with c_ver:
                            time_str = datetime.fromisoformat(v['created_at'].replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M')
                            st.write(f"**Version {v['version_number']}** — Uploaded on {time_str} ({format_size(v['filesize'])})")
                        
                        # Download specific version
                        with c_act_dl:
                            dl_v_resp = api_get(f"/documents/{selected_doc_id}/versions/{v['version_number']}/download")
                            if dl_v_resp and dl_v_resp.status_code == 200:
                                st.download_button(
                                    label="Download",
                                    data=dl_v_resp.content,
                                    file_name=f"v{v['version_number']}_{selected_doc_name}",
                                    key=f"dl_v_{v['id']}"
                                )
                        # Restore version
                        with c_act_rst:
                            if st.button("Restore", key=f"rst_v_{v['id']}", type="primary"):
                                rst_resp = api_post(f"/documents/{selected_doc_id}/versions/{v['version_number']}/restore")
                                if rst_resp and rst_resp.status_code == 200:
                                    st.success(f"Restored to Version {v['version_number']}!")
                                    st.rerun()
                                elif rst_resp is not None:
                                    st.error("Failed to restore.")
            
            with col_right:
                st.subheader("🆕 Commit Newer Version")
                new_v_file = st.file_uploader("Select revised copy", type=["pdf", "docx", "doc", "txt"], key="new_v_upload")
                if new_v_file is not None:
                    new_v_bytes = new_v_file.read()
                    if st.button("Upload Revised Version", type="primary", use_container_width=True):
                        v_files = {"file": (new_v_file.name, new_v_bytes, new_v_file.type)}
                        up_v_resp = api_post(f"/documents/{selected_doc_id}/version", files=v_files)
                        if up_v_resp and up_v_resp.status_code == 201:
                            st.success("Successfully uploaded version upgrade!")
                            st.rerun()
                        elif up_v_resp is not None:
                            st.error(up_v_resp.json().get("detail", "Failed upload."))

# 7. SEARCH HUB PAGE
elif choice == "Search Hub":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">Deep Index Search</h1>
            <p class="header-subtitle">Locate files by details, types, titles, and owners.</p>
        </div>
    """, unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        search_query = st.text_input("Search Filename")
    with c2:
        file_type_filter = st.selectbox("Filter Filetype", ["All", ".pdf", ".docx", ".doc", ".txt"])
        
    params = {}
    if search_query:
        params["search"] = search_query
    if file_type_filter != "All":
        params["filetype"] = file_type_filter
        
    if st.session_state["role"] == "admin":
        uploader_filter = st.text_input("Filter Uploader Username")
        if uploader_filter:
            params["uploader"] = uploader_filter
            
    # Run search
    if st.button("Perform Search Query", type="primary"):
        resp = api_get("/documents", params=params)
        if resp and resp.status_code == 200:
            results = resp.json()
            if not results:
                st.warning("No documents matched the criteria.")
            else:
                st.success(f"Found {len(results)} matches:")
                
                df_res = []
                for doc in results:
                    df_res.append({
                        "ID": doc["id"],
                        "Filename": doc["filename"],
                        "Type": doc["filetype"].upper(),
                        "Size": format_size(doc["filesize"]),
                        "Active Version": f"v{doc['current_version']}",
                        "Upload Timestamp": datetime.fromisoformat(doc['upload_date'].replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M')
                    })
                st.dataframe(pd.DataFrame(df_res), use_container_width=True, hide_index=True)

# 8. ADMIN PANEL PAGE
elif choice == "Admin Control":
    st.markdown("""
        <div class="header-container">
            <h1 class="header-title">System Administration</h1>
            <p class="header-subtitle">Administrative oversight of indexed directory storage capacity, active accounts, and credentials.</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.subheader("🔐 Registered Accounts Database")
    # For internship demo, we will query DB session directly if SQLite, but since it's backend decoupled,
    # let's write a quick endpoint on backend or query all docs as admin.
    # We can retrieve stats and documents uploader information directly.
    # Let's show admin overview list of all files and overall users.
    
    resp_dashboard = api_get("/dashboard")
    if resp_dashboard and resp_dashboard.status_code == 200:
        db_data = resp_dashboard.json()
        
        st.markdown(f"**Total Registered Users**: {db_data['total_users']}")
        st.markdown(f"**Total Tracked Storage Occupancy**: {format_size(db_data['total_storage_bytes'])}")
        
        st.write("---")
        st.subheader("📂 Global Document Catalog")
        
        resp_docs = api_get("/documents")
        if resp_docs and resp_docs.status_code == 200:
            docs_list = resp_docs.json()
            
            df_admin = []
            for doc in docs_list:
                df_admin.append({
                    "Doc ID": doc["id"],
                    "Filename": doc["filename"],
                    "Extension": doc["filetype"],
                    "Size": format_size(doc["filesize"]),
                    "Uploader ID": doc["uploaded_by"],
                    "Current Version": f"v{doc['current_version']}"
                })
            
            if df_admin:
                st.dataframe(pd.DataFrame(df_admin), use_container_width=True, hide_index=True)
            else:
                st.info("No documents uploaded globally.")
