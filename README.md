# Nuclide Data Analysis Application

A web-based Streamlit application for analyzing gamma and beta spectra from PHD (Pulse Height Distribution) data files.

## Features

✨ **Single File Analysis**
- Upload individual PHD files
- View detailed spectrum data and calibration information
- Interactive visualization of gamma and beta spectra
- 2D histogram visualization
- Energy calibration plots

✨ **Multi-File G-Diagram**
- Process multiple PHD files simultaneously
- Generate normalized g-diagrams showing coincidence sums over time
- Statistical analysis and trends
- CSV export of results

✨ **Batch Processing**
- Process large numbers of files
- Comprehensive validation and error reporting
- Summary statistics and validation status
- Batch results export

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/michiellenaerts-rgb/Data-analyse-kluizen.git
cd Data-analyse-kluizen
```

2. Switch to the streamlit-app branch:
```bash
git checkout feature/streamlit-app
```

3. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running Locally

```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

### File Format

PHD files should contain the following sections:

```
#Collection
YYYY/MM/DD HH:MM:SS.fff YYYY/MM/DD HH:MM:SS.fff air_volume_m3

#Processing
xenon_volume_m3

#g_Spectrum
[spectrum data]

#b_Spectrum
[spectrum data]

#g_Energy
energy channel fwhm
[calibration points]

#b_Energy
energy C channel fwhm
[calibration points]

#Histogram
[256x256 histogram data]
STOP
```

## Project Structure

```
Data-analyse-kluizen/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── .streamlit/
│   └── config.toml       # Streamlit configuration
└── utils/
    ├── phd_parser.py     # PHD file parsing functions
    └── visualizations.py # Plotting and visualization functions
```

## Usage Examples

### Example 1: Analyze a Single File

1. Navigate to "Single File Analysis" tab
2. Click "Upload PHD file" and select your .phd file
3. View the summary and explore different analysis tabs

### Example 2: Create a G-Diagram

1. Navigate to "Multi-File G-Diagram" tab
2. Upload multiple PHD files from the same measurement series
3. View the normalized sums plotted over time
4. Export the data as CSV

### Example 3: Batch Validation

1. Navigate to "Batch Processing" tab
2. Upload all your PHD files at once
3. Review validation results and data quality
4. Export the batch results report

## Deployment

### Streamlit Cloud

1. Push your code to GitHub
2. Visit [streamlit.io/cloud](https://streamlit.io/cloud)
3. Connect your GitHub repository
4. Deploy directly from the feature/streamlit-app branch

### Docker

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:

```bash
docker build -t nuclide-analysis .
docker run -p 8501:8501 nuclide-analysis
```

## API Reference

### `phd_parser.parse_phd(file_content)`

Parse PHD file content and extract spectrum data.

**Parameters:**
- `file_content` (str): The content of the PHD file

**Returns:**
- dict: Parsed data with keys for spectra, calibration, and metadata

### `visualizations.plot_spectrum_plotly(spectrum_data, spectrum_type)`

Create interactive plotly plot for spectrum data.

**Parameters:**
- `spectrum_data` (list): Spectrum counts
- `spectrum_type` (str): "Gamma" or "Beta"

**Returns:**
- plotly.graph_objects.Figure: The interactive plot

## Troubleshooting

### File Upload Issues

- Ensure your file has a .phd or .txt extension
- Check that the file size is under 200MB
- Verify the file format matches the expected structure

### Missing Data Warnings

- The application validates all required fields
- Missing data will be reported in validation messages
- Some analyses may be skipped if required data is unavailable

### Performance

- For large batch processing (>100 files), consider processing in smaller batches
- Processing speed depends on file size and system resources

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please open a GitHub issue.

## Authors

- Michiel Lenaerts

## Changelog

### Version 1.0.0 (Current)
- Initial release
- Single file analysis
- Multi-file G-diagram generation
- Batch processing capabilities
- Interactive visualizations
- CSV export functionality
