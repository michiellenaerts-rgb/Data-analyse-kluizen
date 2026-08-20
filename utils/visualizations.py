import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

def plot_spectrum_matplotlib(spectrum_data, spectrum_type="Gamma"):
    """
    Create matplotlib plot for spectrum data.
    
    Parameters:
    spectrum_data (list): Spectrum counts
    spectrum_type (str): Type of spectrum (Gamma or Beta)
    
    Returns:
    matplotlib.figure.Figure: The figure object
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(spectrum_data, color='blue', linewidth=1)
    ax.set_xlabel('Channel')
    ax.set_ylabel('Counts')
    ax.set_title(f'{spectrum_type} Spectrum')
    ax.grid(True, alpha=0.3)
    return fig


def plot_spectrum_plotly(spectrum_data, spectrum_type="Gamma"):
    """
    Create interactive plotly plot for spectrum data.
    
    Parameters:
    spectrum_data (list): Spectrum counts
    spectrum_type (str): Type of spectrum (Gamma or Beta)
    
    Returns:
    plotly.graph_objects.Figure: The figure object
    """
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(range(len(spectrum_data))),
        y=spectrum_data,
        mode='lines',
        name=f'{spectrum_type} Spectrum',
        line=dict(color='blue', width=1)
    ))
    fig.update_layout(
        title=f'Interactive {spectrum_type} Spectrum',
        xaxis_title='Channel',
        yaxis_title='Counts',
        hovermode='x unified',
        height=500
    )
    return fig


def plot_histogram_2d(histogram_data):
    """
    Create 2D heatmap visualization of histogram.
    
    Parameters:
    histogram_data (list): 1D histogram data (256x256 flattened)
    
    Returns:
    plotly.graph_objects.Figure: The heatmap figure
    """
    hist_array = np.array(histogram_data).reshape((256, 256))
    
    fig = go.Figure(data=go.Heatmap(
        z=hist_array,
        colorscale='Viridis',
        colorbar=dict(title='Counts')
    ))
    fig.update_layout(
        title='Coincidence Histogram (2D)',
        xaxis_title='X Channel',
        yaxis_title='Y Channel',
        height=700,
        width=800
    )
    return fig


def plot_energy_calibration(energy_cal_data, spectrum_type="Gamma"):
    """
    Plot energy calibration points.
    
    Parameters:
    energy_cal_data (list): List of (energy, channel) tuples
    spectrum_type (str): Type of spectrum
    
    Returns:
    plotly.graph_objects.Figure: The calibration plot
    """
    if not energy_cal_data:
        fig = go.Figure()
        fig.add_annotation(text="No calibration data available")
        return fig
    
    energies, channels = zip(*energy_cal_data)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(channels),
        y=list(energies),
        mode='markers+lines',
        name='Calibration Points',
        marker=dict(size=8, color='red')
    ))
    fig.update_layout(
        title=f'{spectrum_type} Energy Calibration',
        xaxis_title='Channel',
        yaxis_title='Energy (keV)',
        hovermode='closest',
        height=500
    )
    return fig


def plot_g_diagram(g_diagram_data):
    """
    Create g-diagram plot from multiple samples.
    
    Parameters:
    g_diagram_data (dict): Dictionary with 'datetime' and 'normalized_sum' keys
    
    Returns:
    plotly.graph_objects.Figure: The g-diagram plot
    """
    if not g_diagram_data or len(g_diagram_data.get('datetime', [])) == 0:
        fig = go.Figure()
        fig.add_annotation(text="No data for g-diagram")
        return fig
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=g_diagram_data['datetime'],
        y=g_diagram_data['normalized_sum'],
        mode='markers+lines',
        name='Normalized Sum',
        marker=dict(size=8, color='blue'),
        line=dict(width=2)
    ))
    fig.update_layout(
        title='G-Diagram: Normalized Coincidence Sum vs Collection Datetime',
        xaxis_title='Collection Start DateTime',
        yaxis_title='Normalized Sum (Histogram / (Air Volume × Duration × Xenon Volume))',
        hovermode='x unified',
        height=600
    )
    return fig


def create_summary_report(data, filename):
    """
    Create a text summary of parsed PHD data.
    
    Parameters:
    data (dict): Parsed PHD data
    filename (str): Name of the PHD file
    
    Returns:
    str: Summary report text
    """
    report = f"""\n=== PHD File Analysis Report ===\nFilename: {filename}\n\n"""
    
    if data['collection_date']:
        report += f"Collection Date: {data['collection_date']}\n"
    if data['collection_start_datetime']:
        report += f"Collection Start: {data['collection_start_datetime']}\n"
    if data['collection_end_datetime']:
        report += f"Collection End: {data['collection_end_datetime']}\n"
        duration = (data['collection_end_datetime'] - data['collection_start_datetime']).total_seconds() / 3600
        report += f"Duration: {duration:.2f} hours\n"
    
    report += f"\nVolumes:\n"
    if data['air_volume']:
        report += f"  Air Volume: {data['air_volume']:.6f} m³\n"
    if data['xenon_volume']:
        report += f"  Xenon Volume: {data['xenon_volume']:.6f} m³\n"
    
    report += f"\nData Channels:\n"
    if data['g_spectrum']:
        report += f"  Gamma Spectrum: {len(data['g_spectrum'])} data points\n"
    if data['b_spectrum']:
        report += f"  Beta Spectrum: {len(data['b_spectrum'])} data points\n"
    if data['histogram']:
        report += f"  Histogram: {len(data['histogram'])} data points (256×256 expected)\n"
    
    report += f"\nCalibration Points:\n"
    if data['g_energy_cal']:
        report += f"  Gamma Calibration: {len(data['g_energy_cal'])} points\n"
    if data['b_energy_cal']:
        report += f"  Beta Calibration: {len(data['b_energy_cal'])} points\n"
    
    return report
