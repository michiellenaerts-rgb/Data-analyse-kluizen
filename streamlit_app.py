import sys
from pathlib import Path

# Add the current directory to Python path to ensure imports work correctly
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import pandas as pd
import numpy as np
import io
import tempfile

try:
    from utils.phd_parser import parse_phd, calculate_g_diagram_value, validate_phd_data
    from utils.visualizations import (
        plot_spectrum_plotly, plot_histogram_2d, plot_energy_calibration,
        plot_g_diagram, create_summary_report
    )
except ImportError as e:
    st.error(f"Failed to import modules: {e}")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="Nuclide Data Analysis App",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .section-header {
        color: #1f77b4;
        font-size: 1.5em;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<div class="main-header">🔬 Nuclide Data Analysis Application</div>', unsafe_allow_html=True)
st.markdown("Analyze gamma and beta spectra from PHD (Pulse Height Distribution) data files.")

# Initialize session state
if 'phd_data' not in st.session_state:
    st.session_state.phd_data = {}
if 'g_diagram_data' not in st.session_state:
    st.session_state.g_diagram_data = {'datetime': [], 'normalized_sum': []}

# Sidebar for navigation
st.sidebar.markdown("### 📋 Navigation")
page = st.sidebar.radio("Select Analysis Type:", 
    ["Single File Analysis", "Multi-File G-Diagram", "Batch Processing"])

# ============================================================================
# PAGE 1: SINGLE FILE ANALYSIS
# ============================================================================
if page == "Single File Analysis":
    st.markdown('<div class="section-header">Single File Analysis</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload PHD file",
            type=["phd", "txt"],
            key="single_file"
        )
    
    with col2:
        st.write("")
        st.write("")
        help_expand = st.checkbox("ℹ️ File format info")
    
    if help_expand:
        with st.expander("PHD File Format"):
            st.markdown("""
            - **#Collection**: Start date/time, end date/time, air volume (m³)
            - **#Processing**: Xenon volume (m³)
            - **#g_Spectrum**: Gamma spectrum data
            - **#b_Spectrum**: Beta spectrum data
            - **#g_Energy**: Gamma energy calibration
            - **#b_Energy**: Beta energy calibration
            - **#Histogram**: 2D coincidence histogram (256×256)
            """)
    
    if uploaded_file:
        # Read and parse file
        file_content = uploaded_file.read().decode('utf-8')
        data = parse_phd(file_content)
        st.session_state.phd_data = data
        
        # Validation
        is_valid, issues = validate_phd_data(data)
        
        if not is_valid:
            st.warning("⚠️ File validation issues:")
            for issue in issues:
                st.write(f"  • {issue}")
        else:
            st.success("✅ File loaded successfully")
        
        # Display summary
        st.markdown('<div class="section-header">File Summary</div>', unsafe_allow_html=True)
        summary = create_summary_report(data, uploaded_file.name)
        st.text(summary)
        
        # Analysis tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Gamma Spectrum", "📊 Beta Spectrum", "📈 Histogram", "⚙️ Calibration"])
        
        with tab1:
            if data['g_spectrum']:
                fig = plot_spectrum_plotly(data['g_spectrum'], "Gamma")
                st.plotly_chart(fig, use_container_width=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Counts", f"{sum(data['g_spectrum']):,}")
                with col2:
                    st.metric("Peak Channel", np.argmax(data['g_spectrum']))
            else:
                st.info("No gamma spectrum data available")
        
        with tab2:
            if data['b_spectrum']:
                fig = plot_spectrum_plotly(data['b_spectrum'], "Beta")
                st.plotly_chart(fig, use_container_width=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Counts", f"{sum(data['b_spectrum']):,}")
                with col2:
                    st.metric("Peak Channel", np.argmax(data['b_spectrum']))
            else:
                st.info("No beta spectrum data available")
        
        with tab3:
            if data['histogram']:
                fig = plot_histogram_2d(data['histogram'])
                st.plotly_chart(fig, use_container_width=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Coincidences", f"{sum(data['histogram']):,}")
                with col2:
                    hist_array = np.array(data['histogram']).reshape((256, 256))
                    st.metric("Max Channel Count", np.max(hist_array))
            else:
                st.info("No histogram data available")
        
        with tab4:
            col1, col2 = st.columns(2)
            with col1:
                if data['g_energy_cal']:
                    st.subheader("Gamma Calibration")
                    fig = plot_energy_calibration(data['g_energy_cal'], "Gamma")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No gamma calibration data")
            
            with col2:
                if data['b_energy_cal']:
                    st.subheader("Beta Calibration")
                    fig = plot_energy_calibration(data['b_energy_cal'], "Beta")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No beta calibration data")

# ============================================================================
# PAGE 2: MULTI-FILE G-DIAGRAM
# ============================================================================
elif page == "Multi-File G-Diagram":
    st.markdown('<div class="section-header">G-Diagram Analysis (Multiple Files)</div>', unsafe_allow_html=True)
    
    st.markdown("""
    Upload multiple PHD files to generate a g-diagram showing normalized coincidence 
    sums over collection time.
    """)
    
    uploaded_files = st.file_uploader(
        "Upload PHD files",
        type=["phd", "txt"],
        accept_multiple_files=True,
        key="multi_files"
    )
    
    if uploaded_files:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        g_diagram_data = {'datetime': [], 'normalized_sum': [], 'files': []}
        
        for idx, file in enumerate(uploaded_files):
            status_text.text(f"Processing file {idx + 1}/{len(uploaded_files)}: {file.name}")
            
            try:
                file_content = file.read().decode('utf-8')
                data = parse_phd(file_content)
                
                dt, normalized_val = calculate_g_diagram_value(data)
                
                if dt is not None and normalized_val is not None:
                    g_diagram_data['datetime'].append(dt)
                    g_diagram_data['normalized_sum'].append(normalized_val)
                    g_diagram_data['files'].append(file.name)
                else:
                    status_text.warning(f"⚠️ Could not process {file.name} - missing required data")
            except Exception as e:
                st.error(f"Error processing {file.name}: {str(e)}")
            
            progress_bar.progress((idx + 1) / len(uploaded_files))
        
        status_text.empty()
        progress_bar.empty()
        
        if g_diagram_data['datetime']:
            st.success(f"✅ Successfully processed {len(g_diagram_data['datetime'])} files")
            
            # Sort by datetime
            sorted_indices = np.argsort(g_diagram_data['datetime'])
            g_diagram_data['datetime'] = [g_diagram_data['datetime'][i] for i in sorted_indices]
            g_diagram_data['normalized_sum'] = [g_diagram_data['normalized_sum'][i] for i in sorted_indices]
            g_diagram_data['files'] = [g_diagram_data['files'][i] for i in sorted_indices]
            
            st.session_state.g_diagram_data = g_diagram_data
            
            # Plot g-diagram
            st.markdown('<div class="section-header">G-Diagram Plot</div>', unsafe_allow_html=True)
            fig = plot_g_diagram(g_diagram_data)
            st.plotly_chart(fig, use_container_width=True)
            
            # Data table
            st.markdown('<div class="section-header">Data Table</div>', unsafe_allow_html=True)
            df = pd.DataFrame({
                'File': g_diagram_data['files'],
                'Collection DateTime': g_diagram_data['datetime'],
                'Normalized Sum': g_diagram_data['normalized_sum']
            })
            st.dataframe(df, use_container_width=True)
            
            # Statistics
            st.markdown('<div class="section-header">Statistics</div>', unsafe_allow_html=True)
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Mean", f"{np.mean(g_diagram_data['normalized_sum']):.6f}")
            with col2:
                st.metric("Std Dev", f"{np.std(g_diagram_data['normalized_sum']):.6f}")
            with col3:
                st.metric("Min", f"{np.min(g_diagram_data['normalized_sum']):.6f}")
            with col4:
                st.metric("Max", f"{np.max(g_diagram_data['normalized_sum']):.6f}")
            
            # Download option
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download G-Diagram Data (CSV)",
                data=csv,
                file_name="g_diagram_data.csv",
                mime="text/csv"
            )
        else:
            st.error("❌ No valid data could be extracted from the uploaded files.")

# ============================================================================
# PAGE 3: BATCH PROCESSING
# ============================================================================
elif page == "Batch Processing":
    st.markdown('<div class="section-header">Batch Processing</div>', unsafe_allow_html=True)
    
    st.markdown("""
    Upload multiple PHD files for comprehensive batch analysis and export.
    """)
    
    uploaded_files = st.file_uploader(
        "Upload PHD files for batch processing",
        type=["phd", "txt"],
        accept_multiple_files=True,
        key="batch_files"
    )
    
    if uploaded_files:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        batch_results = []
        
        for idx, file in enumerate(uploaded_files):
            status_text.text(f"Processing {idx + 1}/{len(uploaded_files)}: {file.name}")
            
            try:
                file_content = file.read().decode('utf-8')
                data = parse_phd(file_content)
                is_valid, issues = validate_phd_data(data)
                
                result = {
                    'File': file.name,
                    'Valid': '✅' if is_valid else '❌',
                    'Air Volume (m³)': data['air_volume'],
                    'Xenon Volume (m³)': data['xenon_volume'],
                    'Collection Date': data['collection_date'],
                    'Gamma Counts': len(data['g_spectrum']),
                    'Beta Counts': len(data['b_spectrum']),
                    'Histogram Points': len(data['histogram']),
                    'Issues': '; '.join(issues) if issues else 'None'
                }
                batch_results.append(result)
            except Exception as e:
                batch_results.append({
                    'File': file.name,
                    'Valid': '❌',
                    'Error': str(e)
                })
            
            progress_bar.progress((idx + 1) / len(uploaded_files))
        
        status_text.empty()
        progress_bar.empty()
        
        # Display results table
        st.markdown('<div class="section-header">Batch Processing Results</div>', unsafe_allow_html=True)
        df_batch = pd.DataFrame(batch_results)
        st.dataframe(df_batch, use_container_width=True)
        
        # Summary statistics
        st.markdown('<div class="section-header">Summary</div>', unsafe_allow_html=True)
        valid_files = sum(1 for r in batch_results if r['Valid'] == '✅')
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Files", len(uploaded_files))
        with col2:
            st.metric("Valid Files", valid_files)
        with col3:
            st.metric("Invalid Files", len(uploaded_files) - valid_files)
        
        # Download results
        csv = df_batch.to_csv(index=False)
        st.download_button(
            label="📥 Download Batch Results (CSV)",
            data=csv,
            file_name="batch_processing_results.csv",
            mime="text/csv"
        )

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.9em;'>
    Nuclide Data Analysis Application | PHD File Parser and Analyzer
</div>
""", unsafe_allow_html=True)
