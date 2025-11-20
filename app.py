import streamlit as st
import pandas as pd
import io
import zipfile
import os
import altair as alt
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# ---------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------
FOLDER_ID = "1FWTWkHISKBjpmAgiVzhi7SPmf11gVuZ0SP-8l5qWVUW67b_o3LWPBz9B1wPqI1vFL4XeetpF"
SERVICE_ACCOUNT_FILE = 'secrets.json'

# ---------------------------------------------------------
# DRIVE CONNECTION 
# ---------------------------------------------------------
def get_drive_service():
    # 1. First, look at the Secret Keys in Streamlit Cloud's (Secrets)
    if "gcp_service_account" in st.secrets:
        try:
            creds = service_account.Credentials.from_service_account_info(
                st.secrets["gcp_service_account"],
                scopes=['https://www.googleapis.com/auth/drive']
            )
            return build('drive', 'v3', credentials=creds)
        except Exception as e:
            st.error(f"Secrets Error: {e}")
            return None

    # 2. Otherwise, look at the json file on the local computer
    elif os.path.exists(SERVICE_ACCOUNT_FILE):
        creds = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=['https://www.googleapis.com/auth/drive']
        )
        return build('drive', 'v3', credentials=creds)
    
    # 3.  If neither is present, an error occurs
    else:
        st.error("Authentication Error: No 'secrets.json' found locally and no secrets configured in Streamlit Cloud.")
        return None

# ---------------------------------------------------------
# MAIN APP & LOGIC
# ---------------------------------------------------------
st.set_page_config(page_title="Benchmark Analysis", layout="wide")
st.title("🚀 ROOT/RooFit Benchmark Analysis")

try:
    service = get_drive_service()
except Exception as e:
    st.error(f"Connection Error: {e}")
    service = None

if service:
    try:
        query = f"'{FOLDER_ID}' in parents and trashed = false"
        results = service.files().list(q=query, fields="files(id, name)").execute()
        files = results.get('files', [])
        
        if not files:
            st.warning("No benchmark result files found in this folder.")
        else:
            st.success(f"Found {len(files)} benchmark result(s). Analyzing...")

            all_data = []
            
            with st.spinner('Processing and anonymizing data...'):
                for file in files:
                    file_id = file['id']
                    try:
                        request = service.files().get_media(fileId=file_id)
                        fh = io.BytesIO()
                        downloader = MediaIoBaseDownload(fh, request)
                        done = False
                        while done is False:
                            status, done = downloader.next_chunk()

                        with zipfile.ZipFile(fh) as z:
                            for zip_filename in z.namelist():
                                if zip_filename.endswith('.csv') and 'fit_timing' in zip_filename:
                                    with z.open(zip_filename) as f:
                                        df_temp = pd.read_csv(f, encoding='utf-8', encoding_errors='replace')
                                        
                                        # --- PRIVACY & CLEANUP ---
                                        cols_to_drop = ['Username', 'Machine']
                                        df_temp = df_temp.drop(columns=[c for c in cols_to_drop if c in df_temp.columns])
                                        
                                        all_data.append(df_temp)
                                        
                    except Exception as e:
                        print(f"Error processing file: {e}") 
                        continue

            if all_data:
                final_df = pd.concat(all_data, ignore_index=True)
                
                # --- DATA CLEANING ---
                if 'NumCPU' in final_df.columns:
                    final_df['NumCPU'] = pd.to_numeric(final_df['NumCPU'], errors='coerce')
                    final_df = final_df.dropna(subset=['NumCPU'])
                    final_df['NumCPU'] = final_df['NumCPU'].astype(int)

                # --- DASHBOARD UI ---
                if 'event_size' in final_df.columns:
                    unique_events = final_df['event_size'].unique()
                    selected_event = st.sidebar.selectbox("Select Event Size:", unique_events)
                    
                    filtered_df = final_df[final_df['event_size'] == selected_event].copy()
                    
                    # --- AXIS SETTINGS ---
                    real_max_cpu = filtered_df['NumCPU'].max()
                    max_time = filtered_df['Wall_Time(s)'].max() * 1.05
                    max_speedup = filtered_df['Speedup_Wall'].max() * 1.05

                    # -------------------------------------------------------
                    # CHART 1: Wall Time vs NumCPU
                    # -------------------------------------------------------
                    st.subheader(f"⏱️ Wall-Clock Time ({selected_event} Events)")
                    st.markdown("_Lower time is better._")
                    
                    chart_wall = alt.Chart(filtered_df).mark_line(point=True).encode(
                        x=alt.X('NumCPU', 
                                axis=alt.Axis(tickMinStep=1, title='Number of CPUs (Cores)'), 
                                scale=alt.Scale(domain=[1, real_max_cpu], nice=False)), 
                        y=alt.Y('Wall_Time(s)', 
                                title='Time (seconds)',
                                scale=alt.Scale(domain=[0, max_time], nice=True)), 
                        color='Model',
                        tooltip=['Model', 'NumCPU', 'Wall_Time(s)']
                    ).interactive()

                    st.altair_chart(chart_wall, use_container_width=True)

                    # -------------------------------------------------------
                    # CHART 2: Speedup Scaling
                    # -------------------------------------------------------
                    st.subheader("⚡ Speedup Scaling")
                    st.markdown("_Higher is better._")
                    
                    chart_speedup = alt.Chart(filtered_df).mark_line(point=True).encode(
                        x=alt.X('NumCPU', 
                                axis=alt.Axis(tickMinStep=1, title='Number of CPUs (Cores)'),
                                scale=alt.Scale(domain=[1, real_max_cpu], nice=False)), 
                        y=alt.Y('Speedup_Wall', 
                                title='Speedup Factor',
                                scale=alt.Scale(domain=[0, max_speedup], nice=True)), 
                        color='Model',
                        tooltip=['Model', 'NumCPU', 'Speedup_Wall']
                    ).interactive()

                    st.altair_chart(chart_speedup, use_container_width=True)
                    
                    # -------------------------------------------------------
                    # SUMMARY TABLE
                    # -------------------------------------------------------
                    st.markdown("### 📊 Performance Summary Table")
                    
                    display_cols = ["Model", "OS_Name", "Physical_cores", "NumCPU", "Wall_Time(s)", "Speedup_Wall"]
                    valid_cols = [c for c in display_cols if c in filtered_df.columns]
                    
                    st.dataframe(filtered_df[valid_cols], use_container_width=True)

                else:
                    st.error("Data format error: 'event_size' column missing.")
            else:
                st.info("No valid data could be extracted from the files.")
                    
    except Exception as e:
        st.error(f"System Error: {e}")
