# SAA Swarm Vires Maps

This Python script generates annual maps of the Earth's magnetic field strength at SWARM satellite altitude, with a focus on visualizing the South Atlantic Anomaly (SAA). The SAA is a region where the Earth's magnetic field is significantly weaker, posing risks to satellites and spacecraft.

## Purpose

The script addresses the lack of publicly available SAA maps after 2020. It uses data from ESA's SWARM satellite constellation to create high-resolution grids of magnetic field magnitude (|B|) for each year from 2020 to 2025. These maps help researchers and engineers monitor the SAA's evolution, which is important for satellite operations and radiation protection.

## How It Works

1. **Data Acquisition**: Downloads magnetic field measurements (B_NEC) and auxiliary data (latitude, longitude, radius, spacecraft) from the SWARM mission using the viresclient library.

2. **Data Processing**: 
   - Processes data in monthly chunks to handle large datasets efficiently.
   - Bins the data into a global grid (2° latitude × 2° longitude resolution).
   - Computes the average magnetic field magnitude for each grid cell.

3. **Visualization**:
   - Plots world maps using Cartopy and Matplotlib.
   - Uses a viridis reversed colormap to highlight low-field regions.
   - Adds a red contour line at the 5th percentile of |B| to delineate the SAA boundary.
   - Saves high-resolution PNG images for each year.

## Requirements

- Python 3.8+
- Environment variable `VIRES_TOKEN`: Obtain a token from ESA's VirES service for data access.
- Required Python packages:
  - numpy
  - xarray
  - matplotlib
  - cartopy
  - viresclient

Install dependencies with:
```
pip install -r requirements.txt
```

## Getting access to SWARM data

This project uses the `viresclient` library and ESA VirES/Swarm APIs.

1. Read the viresclient documentation: https://viresclient.readthedocs.io/en/latest/
2. Visit https://vires.services/ and sign in or create an account.
3. In your VirES account, create an access token or API key.
4. Set the token as an environment variable before running the script:
   ```bash
   export VIRES_TOKEN="your_token_here"
   ```
   On Windows PowerShell:
   ```powershell
   $env:VIRES_TOKEN = "your_token_here"
   ```
   On Windows CMD:
   ```cmd
   set VIRES_TOKEN=your_token_here
   ```
5. The script uses `set_token()` from `viresclient` to store the token in `~/.viresclient.ini`.

## Usage

1. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the script:
   ```bash
   python saa_swarm_vires.py
   ```

3. The script will download data for each year (this may take time) and save maps to `~/saa_maps/` (e.g., `saa_2020.png`, `saa_2021.png`, etc.).

## Example output

The generated example map for 2025 is saved as `saa_maps/saa_2025.png` and illustrates the South Atlantic Anomaly region at SWARM altitude.

![Sample SAA map for 2025](saa_maps/saa_2025.png)

## Output

- PNG images showing global magnetic field strength at ~500 km altitude.
- Red contour indicates the approximate SAA boundary (regions with |B| below the 5th percentile).
- Maps are saved with 200 DPI resolution for publication quality.

## Notes

- Data is sourced from SWARM Alpha satellite (SW_OPER_MAGA_LR_1B).
- The script processes data from 2020 to 2025; adjust `YEARS` in the config for other periods.
- Ensure sufficient disk space and internet bandwidth for data downloads.
- This tool fills a gap in publicly available SAA visualizations post-2020.

## License

This project is released under the MIT License. See the `LICENSE` file for details.

## Contributing

Feel free to submit issues or pull requests for improvements.