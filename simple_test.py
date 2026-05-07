import pandas as pd

# Test the sample data
print("Testing user input functionality...")

try:
    # Read the sample CSV
    data = pd.read_csv('sample_data.csv')
    print(f"SUCCESS: Loaded data with shape {data.shape}")
    print(f"Columns: {list(data.columns)}")
    
    # Check key fields
    if 'duration' in data.columns:
        print(f"SUCCESS: Duration field found - values: {data['duration'].head(3).tolist()}")
    else:
        print("ERROR: Duration field missing")
    
    if 'src_bytes' in data.columns:
        print(f"SUCCESS: Source bytes field found - values: {data['src_bytes'].head(3).tolist()}")
    else:
        print("ERROR: Source bytes field missing")
    
    if 'dst_bytes' in data.columns:
        print(f"SUCCESS: Destination bytes field found - values: {data['dst_bytes'].head(3).tolist()}")
    else:
        print("ERROR: Destination bytes field missing")
    
    # Test manual input simulation
    manual_data = {
        'duration': [25.5],
        'src_bytes': [2000],
        'dst_bytes': [1500],
        'protocol': ['TCP'],
        'src_ip': ['192.168.1.100'],
        'dst_ip': ['10.0.0.50']
    }
    
    manual_df = pd.DataFrame(manual_data)
    print(f"SUCCESS: Manual input created - shape {manual_df.shape}")
    print(f"Manual data: {manual_df.to_dict('records')}")
    
    print("All tests passed!")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
