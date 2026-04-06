import os
print("RUNNING FILE:", os.path.abspath(__file__))
import os
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from viresclient import SwarmRequest, set_token

# require token BEFORE configuring viresclient
VIRES_TOKEN = os.getenv("VIRES_TOKEN")
assert VIRES_TOKEN, "Set VIRES_TOKEN environment variable before running."

# Configure viresclient with token using the documented set_token() function
# This writes to ~/.viresclient.ini automatically
set_token("https://vires.services/ows", VIRES_TOKEN)

# -----------------------------
# CONFIG
# -----------------------------
VIRES_URL = "https://vires.services/ows"
SATELLITE = "SW_OPER_MAGA_LR_1B"
YEARS = range(2020, 2026)
LAT_STEP = 2.0
LON_STEP = 2.0
def get_yearly_grid(year, chunk_days=30):
    print(f"Downloading data for {year}...")
    lon_bins = np.arange(-180, 180 + LON_STEP, LON_STEP)
    lat_bins = np.arange(-90, 90 + LAT_STEP, LAT_STEP)
    nx = len(lon_bins) - 1
    ny = len(lat_bins) - 1

    grid_sum = np.zeros((ny, nx), dtype=np.float64)
    grid_count = np.zeros((ny, nx), dtype=np.int64)

    # Create request using configured token (as per viresclient documentation)
    req = SwarmRequest()
    req.set_collection(SATELLITE)
    req.set_products(
        measurements=["B_NEC"],
        auxiliaries=["Latitude", "Longitude", "Radius", "Spacecraft"]
    )


    t0 = np.datetime64(f"{year}-01-01T00:00:00")
    t_end = np.datetime64(f"{year+1}-01-01T00:00:00")
    t = t0
    while t < t_end:
        t_next = min(t + np.timedelta64(chunk_days, "D"), t_end)
        start = str(t.astype("datetime64[s]"))
        end = str(t_next.astype("datetime64[s]"))
        print(f"  chunk {start} -> {end}")

        data = req.get_between(start_time=start, end_time=end)
        ds = data.as_xarray()
        if len(ds["Timestamp"]) == 0:
            t = t_next
            continue

        B = ds["B_NEC"].values
        B_mag = np.linalg.norm(B, axis=1)
        lat = ds["Latitude"].values
        lon = ((ds["Longitude"].values + 180) % 360) - 180

        lat_idx = np.digitize(lat, lat_bins) - 1
        lon_idx = np.digitize(lon, lon_bins) - 1
        valid = (lat_idx >= 0) & (lat_idx < ny) & (lon_idx >= 0) & (lon_idx < nx)

        idx_flat = lat_idx[valid] * nx + lon_idx[valid]
        b_valid = B_mag[valid]

        np.add.at(grid_sum.ravel(), idx_flat, b_valid)
        np.add.at(grid_count.ravel(), idx_flat, 1)

        t = t_next

    mask = grid_count > 0
    grid = np.full_like(grid_sum, np.nan, dtype=np.float64)
    grid[mask] = grid_sum[mask] / grid_count[mask]
    lat_centers = 0.5 * (lat_bins[:-1] + lat_bins[1:])
    lon_centers = 0.5 * (lon_bins[:-1] + lon_bins[1:])
    return lon_centers, lat_centers, grid

# -----------------------------
# HELPER: plot one year
# -----------------------------
def plot_saa_map(year, lon, lat, B_grid):
    out_dir = os.path.join(os.path.expanduser("~"), "saa_maps")
    os.makedirs(out_dir, exist_ok=True)
    fig = plt.figure(figsize=(10, 5))
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.set_global()
    ax.coastlines(color="black", linewidth=0.5)
    ax.gridlines(draw_labels=True, linewidth=0.3, color="gray", alpha=0.5)

    vmin = np.nanpercentile(B_grid, 1)
    vmax = np.nanpercentile(B_grid, 99)
    Lon, Lat = np.meshgrid(lon, lat)

    im = ax.pcolormesh(
        Lon, Lat, B_grid,
        transform=ccrs.PlateCarree(),
        cmap="viridis_r",
        vmin=vmin, vmax=vmax,
        shading="auto"
    )
    saa_threshold = np.nanpercentile(B_grid, 5)
    ax.contour(Lon, Lat, B_grid,
               levels=[saa_threshold], colors="red", linewidths=1.2,
               transform=ccrs.PlateCarree())

    ax.set_title(f"Swarm |B| at satellite altitude – {year}\nSAA region ≲ {saa_threshold:.1f} nT (red contour)")
    cb = plt.colorbar(im, ax=ax, orientation="horizontal", pad=0.05)
    cb.set_label("|B| (nT)")

    out_path = os.path.join(out_dir, f"saa_{year}.png")
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_path}")

# -----------------------------
# MAIN
# -----------------------------
if __name__ == "__main__":
    test_years = [2020, 2021, 2022, 2023, 2024, 2025]
    for year in test_years:
        lon, lat, B_grid = get_yearly_grid(year)
        plot_saa_map(year, lon, lat, B_grid)
