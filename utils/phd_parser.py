import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def parse_phd(file_content):
    """
    Parse PHD file content and extract spectrum data, calibration, and metadata.
    
    Parameters:
    file_content (str): The content of the PHD file
    
    Returns:
    dict: Parsed data including spectra, calibration, and collection metadata
    """
    lines = file_content.strip().split('\n')
    
    data = {
        'g_spectrum': [], 
        'b_spectrum': [], 
        'g_energy_cal': [], 
        'b_energy_cal': [], 
        'histogram': [],
        'air_volume': None, 
        'collection_start_datetime': None, 
        'collection_end_datetime': None,
        'xenon_volume': None, 
        'collection_date': None
    }
    current_section = None
    
    expect_collection_data = False
    expect_processing_data = False
    
    for line in lines:
        line = line.strip()
        
        if not line:
            continue
        
        if line.startswith('#'):
            current_section = line
            expect_collection_data = (current_section == '#Collection')
            expect_processing_data = (current_section == '#Processing')
            continue
        
        parts = line.split()
        if not parts:
            continue
        
        # Handle collection data after #Collection header
        if expect_collection_data:
            if len(parts) >= 5:
                try:
                    start_date_str_with_slash = parts[0]
                    start_time_str_with_sec = parts[1]
                    end_date_str_with_slash = parts[2]
                    end_time_str_with_sec = parts[3]
                    data['air_volume'] = float(parts[4])
                    
                    start_dt_str = f"{start_date_str_with_slash} {start_time_str_with_sec}"
                    end_dt_str = f"{end_date_str_with_slash} {end_time_str_with_sec}"
                    data['collection_start_datetime'] = pd.to_datetime(start_dt_str, format='%Y/%m/%d %H:%M:%S.%f')
                    data['collection_end_datetime'] = pd.to_datetime(end_dt_str, format='%Y/%m/%d %H:%M:%S.%f')
                    data['collection_date'] = data['collection_start_datetime'].date()
                except (ValueError, IndexError) as e:
                    print(f"Warning: Could not parse collection data from line: '{line}'. Error: {e}")
            else:
                try:
                    data['air_volume'] = float(parts[-1])
                except ValueError:
                    print(f"Warning: Could not parse air volume from line: '{line}'")
            expect_collection_data = False
        
        # Handle processing data after #Processing header
        elif expect_processing_data:
            if len(parts) >= 1:
                try:
                    data['xenon_volume'] = float(parts[0])
                except ValueError as e:
                    print(f"Warning: Could not parse xenon volume from line: '{line}'. Error: {e}")
            expect_processing_data = False
        
        # Handle spectrum and calibration data
        elif current_section == '#g_Spectrum':
            if len(parts) > 2 and parts[0] != '256':
                data['g_spectrum'].extend([int(x) for x in parts[1:]])
        
        elif current_section == '#b_Spectrum':
            if len(parts) > 2 and parts[0] != '256':
                data['b_spectrum'].extend([int(x) for x in parts[1:]])
        
        elif current_section == '#g_Energy':
            try:
                data['g_energy_cal'].append((float(parts[0]), float(parts[1])))
            except (ValueError, IndexError):
                pass
        
        elif current_section == '#b_Energy':
            if len(parts) >= 4 and parts[1] == 'C':
                data['b_energy_cal'].append((float(parts[0]), float(parts[2])))
            elif len(parts) >= 3:
                try:
                    data['b_energy_cal'].append((float(parts[0]), float(parts[1])))
                except ValueError:
                    pass
        
        elif current_section == '#Histogram':
            if parts[0] != '256':
                data['histogram'].extend([int(x) for x in parts if x != 'STOP'])
    
    return data


def calculate_g_diagram_value(data):
    """
    Calculate normalized histogram sum for g-diagram.
    
    Parameters:
    data (dict): Parsed PHD data
    
    Returns:
    tuple: (collection_datetime, normalized_value) or (None, None) if invalid
    """
    if not data['histogram']:
        return None, None
    if data['air_volume'] is None or data['air_volume'] == 0:
        return None, None
    if data['xenon_volume'] is None or data['xenon_volume'] == 0:
        return None, None
    if data['collection_start_datetime'] is None or data['collection_end_datetime'] is None:
        return None, None
    
    hist_array = np.array(data['histogram']).reshape((256, 256))
    total_histogram_sum = np.sum(hist_array)
    
    collection_duration_seconds = (data['collection_end_datetime'] - data['collection_start_datetime']).total_seconds()
    collection_duration_hours = collection_duration_seconds / 3600.0
    
    if collection_duration_hours == 0:
        return None, None
    
    normalized_value = total_histogram_sum / (data['air_volume'] * collection_duration_hours * data['xenon_volume'])
    
    return data['collection_start_datetime'], normalized_value


def validate_phd_data(data):
    """
    Validate parsed PHD data and return status and issues.
    
    Parameters:
    data (dict): Parsed PHD data
    
    Returns:
    tuple: (is_valid, issues_list)
    """
    issues = []
    
    if data['collection_start_datetime'] is None:
        issues.append("Missing collection start datetime")
    if data['collection_end_datetime'] is None:
        issues.append("Missing collection end datetime")
    if data['air_volume'] is None or data['air_volume'] == 0:
        issues.append("Missing or zero air volume")
    if data['xenon_volume'] is None or data['xenon_volume'] == 0:
        issues.append("Missing or zero xenon volume")
    if not data['histogram']:
        issues.append("Missing histogram data")
    if not data['g_spectrum']:
        issues.append("Missing gamma spectrum")
    if not data['b_spectrum']:
        issues.append("Missing beta spectrum")
    
    return len(issues) == 0, issues
