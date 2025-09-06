# extract_nc.py
import xarray as xr

def extract_nc_text(file_path):
    ds = xr.open_dataset(file_path)
    text_data = ""
    for var in ds.data_vars:
        values = ds[var].values.flatten()
        text_data += f"{var}: {values[:5]} ...\n"  # Sample first 5 values
    return text_data
